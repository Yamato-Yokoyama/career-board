"""進捗の窓（叩き台）：progress.json を読んで、プロジェクトごとの進捗をターミナルに出す。

動かし方：.venv/bin/python board.py
キー：← → か 1〜9 でプロジェクト切り替え／r 読み直し／q 終わる
progress.json が書き換わったら、2秒以内に自動で読み直す。
5分ごとに GitHub の最新の印（コミットの番号）だけを1行聞き、変わっていたときだけ git pull する。
"""

import json
import subprocess
from pathlib import Path

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.widgets import DataTable, Footer, Label, ListItem, ListView, ProgressBar, Static, TabbedContent, TabPane

DATA = Path(__file__).with_name("progress.json")
PULL_EVERY = 300  # 秒


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def percent(p: dict) -> int:
    ms = p.get("milestones", [])
    return round(100 * sum(m["done"] for m in ms) / len(ms)) if ms else 0


class Board(App):
    CSS = """
    Screen { background: #05070d; color: #c8f7ff; }
    #side { width: 26; border: round #00e5ff; padding: 0 1; }
    #side ListItem { background: #05070d; }
    #side ListItem.--highlight { background: #003b46; }
    #main { border: round #39ff14; padding: 0 1; }
    #title { color: #39ff14; text-style: bold; }
    #now { color: #ffe600; margin: 1 0 0 0; }
    #due { color: #ff2e88; }
    #link { color: #00e5ff; }
    ProgressBar Bar > .bar--bar { color: #39ff14; }
    ProgressBar Bar > .bar--complete { color: #00e5ff; }
    DataTable { background: #05070d; }
    DataTable > .datatable--header { background: #0b1a2a; color: #00e5ff; }
    #stamp { color: #5b6b80; }
    """
    BINDINGS = [
        Binding("left", "move(-1)", "前"), Binding("right", "move(1)", "次"),
        Binding("r", "reload", "読み直し"), Binding("q", "quit", "終わる"),
    ] + [Binding(str(i), f"pick({i - 1})", show=False) for i in range(1, 10)]

    def __init__(self) -> None:
        super().__init__()
        self.data = load()
        self.idx = 0
        self.mtime = DATA.stat().st_mtime

    def compose(self) -> ComposeResult:
        with Horizontal():
            yield ListView(id="side")
            with Vertical(id="main"):
                yield Label(id="title")
                yield ProgressBar(total=100, show_eta=False, id="bar")
                yield Label(id="now")
                yield Label(id="due")
                yield Label(id="link")
                with TabbedContent():
                    with TabPane("今日", id="t-today"):
                        yield DataTable(id="today", cursor_type="none")
                    with TabPane("マイルストーン", id="t-ms"):
                        yield DataTable(id="ms", cursor_type="none")
                    with TabPane("関数の早見表", id="t-gl"):
                        yield DataTable(id="gl", cursor_type="none")
                    with TabPane("実装したこと", id="t-log"):
                        yield DataTable(id="log", cursor_type="none")
                yield Static(id="stamp")
        yield Footer()

    def on_mount(self) -> None:
        self.title = "進捗の窓"
        self.refresh_all()
        self.set_interval(2, self.watch_file)
        self.set_interval(PULL_EVERY, self.pull)
        self.pulled = "まだ"

    def refresh_all(self) -> None:
        side = self.query_one("#side", ListView)
        side.clear()
        for i, p in enumerate(self.data["projects"]):
            side.append(ListItem(Label(f"{i + 1}. {p['name']}  {percent(p)}%")))
        side.index = self.idx
        self.show(self.idx)

    def show(self, i: int) -> None:
        p = self.data["projects"][i]
        ms = p.get("milestones", [])
        done = sum(m["done"] for m in ms)
        self.query_one("#title", Label).update(f"▌{p['name']}   {done}/{len(ms)}")
        self.query_one("#bar", ProgressBar).update(progress=percent(p))
        self.query_one("#now", Label).update(f"▶ 今ここ：{p.get('current', '')}")
        self.query_one("#due", Label).update(f"⏱ 期限：{p['due']}" if p.get("due") else "")
        self.query_one("#link", Label).update("\n".join(f"🔗 {l}" for l in p.get("links", [])))
        mark = lambda d: "✔" if d else "·"
        for tid, rows, cols in [
            ("#today", [(mark(t["done"]), t["task"]) for t in p.get("today", [])], ("", "今日のタスク")),
            ("#ms", [(mark(m["done"]), m["task"]) for m in ms], ("", "マイルストーン")),
            ("#gl", [(g["name"], g["file"], g["purpose"], g["io"]) for g in p.get("glossary", [])],
             ("関数", "ファイル", "何をする", "入力 → 出力")),
            ("#log", [(l["date"], l["what"]) for l in reversed(p.get("log", []))], ("日付", "実装したこと（新しい順）")),
        ]:
            t = self.query_one(tid, DataTable)
            t.clear(columns=True)
            t.add_columns(*cols)
            t.add_rows(rows)
        self.query_one("#stamp", Static).update(
            f"更新：{self.data.get('updated', '')}　最後の git pull：{getattr(self, 'pulled', 'まだ')}")

    def on_list_view_highlighted(self, ev: ListView.Highlighted) -> None:
        if ev.list_view.index is not None and ev.list_view.index != self.idx:
            self.idx = ev.list_view.index
            self.show(self.idx)

    def action_move(self, d: int) -> None:
        self.action_pick((self.idx + d) % len(self.data["projects"]))

    def action_pick(self, i: int) -> None:
        if 0 <= i < len(self.data["projects"]):
            self.idx = i
            self.query_one("#side", ListView).index = i
            self.show(i)

    def action_reload(self) -> None:
        self.data = load()
        self.idx = min(self.idx, len(self.data["projects"]) - 1)
        self.refresh_all()

    def pull(self) -> None:
        """裏で git pull。失敗しても画面は止めない（ネットが切れているときなど）。"""
        self.run_worker(self._pull, thread=True, exclusive=True)

    def _pull(self) -> None:
        from datetime import datetime
        run = lambda *a: subprocess.run(["git", *a], cwd=DATA.parent, capture_output=True, text=True)
        remote = run("ls-remote", "origin", "HEAD").stdout.split("\t")[0]  # GitHub の最新の番号（数十バイト）
        local = run("rev-parse", "HEAD").stdout.strip()
        now = datetime.now().strftime("%H:%M")
        if not remote:
            self.pulled = f"{now}（つながらない）"
        elif remote == local:
            self.pulled = f"{now}（変更なし）"
        else:
            r = run("pull", "--ff-only", "-q")
            self.pulled = f"{now}（更新した）" if r.returncode == 0 else f"{now}（pull 失敗）"

    def watch_file(self) -> None:
        m = DATA.stat().st_mtime
        if m != self.mtime:
            self.mtime = m
            self.action_reload()


if __name__ == "__main__":
    Board().run()
