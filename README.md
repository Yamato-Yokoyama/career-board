# career-board

Two small tools for keeping a job search and a side project in step, run from the terminal.

| Folder | What it does |
|---|---|
| `board/` | A terminal dashboard ([Textual](https://textual.textualize.io/)) that reads `progress.json`: progress per project, the current step, today's tasks, a function glossary and a log of what was built. It checks GitHub every 5 minutes and pulls only when there is a new commit, so an agent (or you) can update the JSON from anywhere. |
| `tracker/` | A weekly report of which skills job postings ask for and which of them you have. A GitHub Action rewrites `tracker/README.md` every Saturday and appends to `reports/history.csv`, so you can see the trend. |

## How the tracker counts

- Input: `jobs/jobs.jsonl` (one posting per line) and `jobs/pages/<id>.txt` (the posting text).
- Skills are regular expressions in `skills/keywords.yml`. Add one line to track a new skill.
- A skill counts for a posting only if its BM25 term weight (k1 = 1.2, b = 0.75) is at least 1.0, which is one mention in a page of average length. A single mention in a long page, such as a menu item, does not count.
- `idf` shows how specific a skill is: high means only a few postings ask for it.
- No LLM is used. It is keyword matching, so expect some false hits.

## Where the posting text comes from

This repo does **not** include a scraper. Put the text of postings you saved into `jobs/pages/` yourself (copy and paste, or your own tool). If you automate it, respect each site's `robots.txt` and terms of use, and keep the text private.

## Run

```
# board
cd board && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python board.py
# keys: ← → or 1-9 switch project, r reload, q quit
# macOS: add start-board.command to Login Items to open it after every login

# tracker
cd tracker && pip install pyyaml && python scripts/weekly.py
```

The sample data is made up. The UI text is in Japanese.
