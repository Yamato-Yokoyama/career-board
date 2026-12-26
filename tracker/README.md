# Career：求人 × 手持ち（2026-W52・2026-12-26）

毎週土曜に GitHub Actions が自動で書き直す。手で直さない（直すのは skills/ と jobs/）。

## 今週増えた手持ち（skills/inbox.md の直近7日）

- 2026-12-21 | sample-project | rag_search | Built a BM25 baseline

## 求人の状況

| 状態 | 件数 |
|---|---|
| to_apply | 1 |
| watching | 1 |

## グラフ：求められる割合（棒）と手持ち（線・レベル×33）

```mermaid
xychart-beta
    title "上位12の技術：求人の割合 % と手持ち"
    x-axis ["python", "llm", "agents", "rag_search", "docker_k8s", "ci_cd", "cloud", "prompt_injection", "ai_safety", "soc_siem", "vuln_owasp", "typescript_js"]
    y-axis "%" 0 --> 100
    bar [100, 100, 100, 50, 50, 50, 50, 50, 50, 50, 50, 0]
    line [99, 66, 33, 66, 33, 0, 0, 0, 0, 0, 0, 0]
```

棒が高くて線が低い所＝穴。

```mermaid
pie showData
    title "求人の状態"
    "to_apply" : 1
    "watching" : 1
```

## 求められる技術 × 手持ち（追っている求人 2件のうち本文を読めた 2件）

求める割合（BM25）＝長いページに1回だけ出る言葉（メニューなど）を外して数えた割合。1回でも＝単純に1回でも出た割合。
idf＝大きいほど一部の求人だけが求める技術。Δ＝先週との差（BM25 の方）。手持ち：0 なし／1 触った／2 使った／3 説明できる

| まとまり | 技術 | 求める割合（BM25） | 1回でも | idf | Δ | 手持ち | 穴 |
|---|---|---|---|---|---|---|---|
| 言語 | python | 100% | 100% | 0.18 | new | 3 |  |
| AI | llm | 100% | 100% | 0.18 | new | 2 |  |
| AI | agents | 100% | 100% | 0.18 | new | 1 | ⚠️ |
| AI | rag_search | 50% | 50% | 0.69 | new | 2 |  |
| 運用 | docker_k8s | 50% | 50% | 0.69 | new | 1 | ⚠️ |
| 運用 | ci_cd | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| 運用 | cloud | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| セキュリティ | prompt_injection | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| セキュリティ | ai_safety | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| セキュリティ | soc_siem | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| セキュリティ | vuln_owasp | 50% | 50% | 0.69 | new | 0 | ⚠️ |
| 言語 | typescript_js | 0% | 0% | 1.79 | new | 0 |  |
| 言語 | java | 0% | 0% | 1.79 | new | 0 |  |
| 言語 | cpp | 0% | 0% | 1.79 | new | 0 |  |
| 言語 | sql | 0% | 0% | 1.79 | new | 0 |  |
| AI | evaluation | 0% | 0% | 1.79 | new | 2 |  |
| AI | nlp | 0% | 0% | 1.79 | new | 0 |  |
| AI | ml_basics | 0% | 0% | 1.79 | new | 0 |  |
| AI | deep_learning | 0% | 0% | 1.79 | new | 0 |  |
| AI | pytorch | 0% | 0% | 1.79 | new | 0 |  |
| AI | fine_tuning | 0% | 0% | 1.79 | new | 0 |  |
| AI | langchain | 0% | 0% | 1.79 | new | 0 |  |
| 開発 | backend_api | 0% | 0% | 1.79 | new | 0 |  |
| 開発 | frontend | 0% | 0% | 1.79 | new | 0 |  |
| 運用 | mlops | 0% | 0% | 1.79 | new | 0 |  |
| 運用 | data_pipeline | 0% | 0% | 1.79 | new | 0 |  |
| 運用 | git | 0% | 0% | 1.79 | new | 0 |  |
| セキュリティ | security | 0% | 0% | 1.79 | new | 0 |  |

⚠️ ＝ 求人の2割以上に出てくるのに、手持ちが 0〜1

## 会社ごとに何月に求人が出たか（レーダーに入った月・上位30社）

| 会社 | 2026-11 | 2026-12 | 計 |
|---|---|---|---|
| Example AI GmbH | 1 |  | 1 |
| Example Security AG |  | 1 | 1 |

注：レーダーが見つけた月で、会社が出した月とは少しずれる。1年分たまると「毎年この月」が見える。

## グラフ：週ごとの推移（上位5の技術・求人の割合 %）

```mermaid
xychart-beta
    title "線1 python ／ 線2 llm ／ 線3 agents ／ 線4 rag_search ／ 線5 docker_k8s"
    x-axis ["2026-W52"]
    y-axis "%" 0 --> 100
    line [100]
    line [100]
    line [100]
    line [50]
    line [50]
```

1週目は点だけ。毎週土曜に1点ずつ増える。

