"""毎週の集計：求人で求められる技術の割合・自分の手持ち・今週増えたもの・会社ごとの求人の月を README に書く。

入力：jobs/jobs.jsonl（求人）・jobs/pages/*.txt（本文）・skills/keywords.yml・skills/mine.yml・skills/inbox.md
出力：README.md（いちばん新しい週）・reports/<年-W週>.md（その週の写し）・reports/history.csv（推移・1週1行ずつ足す）
LLM は使わない。キーワードの一致を数えるだけ（"react quickly" のような誤爆はありうる）。
"""

import csv
import datetime as dt
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
ACTIVE = {"to_apply", "watching", "applied", "rejected"}


def load_jobs() -> list[dict]:
    return [json.loads(l) for l in (ROOT / "jobs/jobs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def job_text(j: dict) -> tuple[str, bool]:
    """本文があれば本文、なければ職種名＋メモ（短いので数えにくい）。2つ目は本文かどうか。"""
    p = ROOT / "jobs/pages" / f"{j['id']}.txt"
    if p.exists():
        return p.read_text(encoding="utf-8"), True
    return f"{j.get('title', '')} {j.get('notes', '')}", False


K1, B = 1.2, 0.75  # BM25 のふつうの値
THRESHOLD = 1.0    # 「平均の長さのページに1回出る」強さ。これ以上なら「求めている」と数える


def demand(jobs: list[dict], kw: dict) -> tuple[dict[str, int], dict[str, int], dict[str, float], int]:
    """本文が読めた求人で、各技術を (1) 1回でも出る割合 (2) BM25 で数えた割合 (3) idf を出す。

    (2) の考え方：BM25 の「回数の頭打ち」と「長さの割引」の部分だけを使う。
        sat = tf × (k1+1) ÷ (tf + k1 × (1 − b + b × 長さ ÷ 平均の長さ))
        長いページ（メニューや会社の紹介が多い）に1回だけ出る言葉は sat < 1 → 数えない。
        短い本文に出る・何度も出る言葉は sat ≥ 1 → 数える。
    (3) idf：多くの求人に出る技術ほど小さい（＝どこでも言われる）。少ない求人にだけ出る技術ほど大きい。
    """
    texts = [t for t, full in (job_text(j) for j in jobs) if full]
    n = len(texts) or 1
    lens = [len(t.split()) for t in texts]
    avg = sum(lens) / n if texts else 1
    raw, bm, idf = {}, {}, {}
    for k, v in kw.items():
        pat = re.compile(v["re"], re.I)
        tfs = [len(pat.findall(t)) for t in texts]
        sats = [tf * (K1 + 1) / (tf + K1 * (1 - B + B * dl / avg)) if tf else 0 for tf, dl in zip(tfs, lens)]
        df = sum(tf > 0 for tf in tfs)
        raw[k] = round(100 * df / n)
        bm[k] = round(100 * sum(s >= THRESHOLD for s in sats) / n)
        idf[k] = round(math.log((n - df + 0.5) / (df + 0.5) + 1), 2)
    return raw, bm, idf, len(texts)


def inbox_since(days: int) -> list[str]:
    cut = dt.date.today() - dt.timedelta(days=days)
    out = []
    for line in (ROOT / "skills/inbox.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"- (\d{4}-\d{2}-\d{2}) \|", line)
        if m and dt.date.fromisoformat(m.group(1)) > cut:
            out.append(line)
    return out


def last_week(hist: Path, week: str) -> dict[str, float]:
    """今週より前の、いちばん新しい週の数字（同じ週に2回回しても、比べる相手は先週のまま）。"""
    if not hist.exists():
        return {}
    rows = [r for r in csv.DictReader(hist.open(encoding="utf-8")) if r["week"] < week]
    if not rows:
        return {}
    last = rows[-1]["week"]
    return {r["skill"]: float(r["demand"]) for r in rows if r["week"] == last}


def main() -> None:
    today = dt.date.today()
    week = f"{today.isocalendar().year}-W{today.isocalendar().week:02d}"
    kw = yaml.safe_load((ROOT / "skills/keywords.yml").read_text(encoding="utf-8"))
    mine = yaml.safe_load((ROOT / "skills/mine.yml").read_text(encoding="utf-8"))
    jobs = load_jobs()
    active = [j for j in jobs if j.get("status") in ACTIVE]
    raw, dem, idf, n_read = demand(active, kw)
    hist = ROOT / "reports/history.csv"
    prev = last_week(hist, week)

    L = [f"# Career：求人 × 手持ち（{week}・{today}）", "",
         "毎週土曜に GitHub Actions が自動で書き直す。手で直さない（直すのは skills/ と jobs/）。", ""]

    # 1. 今週増えた手持ち
    L += ["## 今週増えた手持ち（skills/inbox.md の直近7日）", ""]
    L += inbox_since(7) or ["- なし"]
    L += [""]

    # 2. 求人の状況
    st = Counter(j.get("status") for j in jobs)
    L += ["## 求人の状況", "",
          "| 状態 | 件数 |", "|---|---|"] + [f"| {k} | {v} |" for k, v in st.most_common()] + [""]

    # 2b. グラフ（GitHub の README で Mermaid として絵になる）
    top = sorted(kw, key=lambda k: -dem[k])[:12]
    lv = lambda k: (mine.get(k) or {}).get("level", 0)
    L += ["## グラフ：求められる割合（棒）と手持ち（線・レベル×33）", "", "```mermaid", "xychart-beta",
          '    title "上位12の技術：求人の割合 % と手持ち"',
          "    x-axis [" + ", ".join(f'"{k}"' for k in top) + "]",
          '    y-axis "%" 0 --> 100',
          "    bar [" + ", ".join(str(dem[k]) for k in top) + "]",
          "    line [" + ", ".join(str(lv(k) * 33) for k in top) + "]", "```", "",
          "棒が高くて線が低い所＝穴。", ""]
    L += ["```mermaid", "pie showData", '    title "求人の状態"'] + \
         [f'    "{k}" : {v}' for k, v in Counter(j.get("status") for j in jobs).most_common()] + ["```", ""]

    # 3. 求められる技術 × 手持ち
    L += [f"## 求められる技術 × 手持ち（追っている求人 {len(active)}件のうち本文を読めた {n_read}件）", "",
          "求める割合（BM25）＝長いページに1回だけ出る言葉（メニューなど）を外して数えた割合。1回でも＝単純に1回でも出た割合。",
          "idf＝大きいほど一部の求人だけが求める技術。Δ＝先週との差（BM25 の方）。手持ち：0 なし／1 触った／2 使った／3 説明できる", "",
          "| まとまり | 技術 | 求める割合（BM25） | 1回でも | idf | Δ | 手持ち | 穴 |", "|---|---|---|---|---|---|---|---|"]
    for k in sorted(kw, key=lambda k: -dem[k]):
        lv = (mine.get(k) or {}).get("level", 0)
        d = f"{dem[k] - prev[k]:+.0f}" if k in prev else "new"
        gap = "⚠️" if dem[k] >= 20 and lv <= 1 else ""
        L.append(f"| {kw[k]['group']} | {k} | {dem[k]}% | {raw[k]}% | {idf[k]} | {d} | {lv} | {gap} |")
    L += ["", "⚠️ ＝ 求人の2割以上に出てくるのに、手持ちが 0〜1", ""]

    # 3b. 分野（axis）ごと：その分野の求人だけで数えた上位10
    for axis in sorted({j.get("axis") for j in active if j.get("axis")}):
        sub = [j for j in active if j.get("axis") == axis]
        _, d2, _, n2 = demand(sub, kw)
        if n2 < 5:
            continue
        top10 = sorted(kw, key=lambda k: -d2[k])[:10]
        L += [f"### 分野 {axis} の求人だけ（本文 {n2}件）：上位10", "",
              " ／ ".join(f"{k} {d2[k]}%（手持ち {(mine.get(k) or {}).get('level', 0)}）" for k in top10), ""]

    # 4. 会社ごとに何月に求人が出たか（レーダーに入った月）
    by = defaultdict(Counter)
    for j in jobs:
        m = (j.get("createdAt") or "")[:7]
        if m:
            by[j["company"]][m] += 1
    months = sorted({m for c in by.values() for m in c})
    top = sorted(by, key=lambda c: -sum(by[c].values()))[:30]
    L += ["## 会社ごとに何月に求人が出たか（レーダーに入った月・上位30社）", "",
          "| 会社 | " + " | ".join(months) + " | 計 |", "|---|" + "---|" * (len(months) + 1)]
    for c in top:
        L.append(f"| {c} | " + " | ".join(str(by[c][m] or "") for m in months) + f" | {sum(by[c].values())} |")
    L += ["", "注：レーダーが見つけた月で、会社が出した月とは少しずれる。1年分たまると「毎年この月」が見える。", ""]

    # 6. 推移のグラフ（週ごと・上位5の技術。2週目から線になる）
    old = list(csv.DictReader(hist.open(encoding="utf-8"))) if hist.exists() else []
    weeks = sorted({r["week"] for r in old if r["week"] != week} | {week})
    hv = {(r["week"], r["skill"]): r["demand"] for r in old}
    for k in kw:
        hv[(week, k)] = dem[k]
    top5 = sorted(kw, key=lambda k: -dem[k])[:5]
    L += ["## グラフ：週ごとの推移（上位5の技術・求人の割合 %）", "", "```mermaid", "xychart-beta",
          '    title "' + " ／ ".join(f"線{i + 1} {k}" for i, k in enumerate(top5)) + '"',
          "    x-axis [" + ", ".join(f'"{w}"' for w in weeks) + "]", '    y-axis "%" 0 --> 100'] + \
         ["    line [" + ", ".join(str(hv.get((w, k), 0)) for w in weeks) + "]" for k in top5] + ["```", "",
          "1週目は点だけ。毎週土曜に1点ずつ増える。", ""]

    text = "\n".join(L) + "\n"
    (ROOT / "README.md").write_text(text, encoding="utf-8")
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / f"reports/{week}.md").write_text(text, encoding="utf-8")

    # 5. 推移：同じ週を2回回したら上書き
    rows = list(csv.DictReader(hist.open(encoding="utf-8"))) if hist.exists() else []
    rows = [r for r in rows if r["week"] != week]
    rows += [{"week": week, "skill": k, "demand": dem[k], "demand_any": raw[k], "idf": idf[k],
              "mine": (mine.get(k) or {}).get("level", 0), "jobs_read": n_read} for k in kw]
    with hist.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["week", "skill", "demand", "demand_any", "idf", "mine", "jobs_read"])
        w.writeheader()
        w.writerows(rows)
    print(f"{week}：求人 {len(jobs)}件（追っている {len(active)}・本文 {n_read}）→ README.md")


if __name__ == "__main__":
    main()
