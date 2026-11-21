# 全链路血缘表（实验 08）

所有值来自当前工作区的实际文件与 `outputs/lab08/release_checks.json`。本表说明每个产物由谁产生、被谁使用，以及当前版本。

| 前序实验 | 产物 / 实际输入 | 当前哈希或版本 | 下游使用 |
|---|---|---|---|
| 01 | 原始事件 JSONL（3,892,184 字节） | `0d93bcd25e28047f804238c220bdb5b1d2dadf328647c07de85ba0104e8e2854` | 实验 02 清洗 |
| 02 | `data/silver/events.parquet`（20,000 行，224,693 字节） | `516b3d78aab91c1487d9a24979eaef514c5acb7309d0d82a6688a762836634dc` | 实验 03 批处理、实验 04 入库、第九项检查 |
| 02 | `data/manifests/silver.json` | `silver_sha256=516b3d78…`，rows=20000，contract_version=2 | 第九项检查 |
| 03 | Dask 2 workers / 4 分区，43 个任务 | 聚合与 DuckDB 一致，`silver_sha256=516b3d78…` | 证明 silver 批处理结果 |
| 04 | `data/state/runs/677a780d3ecc/events.sqlite` | 数据库 `448312a4878227cb193396fe349ebc9f707229876be1c7a646f8f519157d8367` | 实验 07 统计、实验 08 重放检查 |
| 04 | `data/state/latest.json` | run_id `677a780d3ecc`，source_sha256 `516b3d78…`，stats_sha256 `d9d4eb24…`，final_offset 20002 | 定位当前数据库；第九项检查的第二处比较 |
| 04 | `data/gold/realtime_service.json` | `d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c` | 实验 07 统计工具 |
| 05 | `data/indexes/knowledge.manifest.json` | index_version `e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb`；source `386bb12f…`；stats `d9d4eb24…` | 实验 06 评价、实验 07 服务、实验 08 门禁 |
| 06 | `outputs/lab06/evaluation_test_extractive.json` | `7bc0c0f895f12ba3d3d1d18c9b61a998faf3d06bd669c870d326d3c545bbcf43`；题集 `80ca8013…`；代码 `f26a8edf…`；冻结记录 `f94fd370…` | 门禁的冻结评价检查 |
| 07 | `outputs/lab07/load_test.json` | `aff1c1a3b2fac9747ee2b516a1beb05804187c4b3f9233d3d75cbf5f1e1ad6ee`；20 请求、0 错误、p95 22.531 ms | 门禁的 HTTP 证据检查 |
| 08 | `outputs/lab08/release_checks.json` | 基线 8/8（run `a1f05881…`）；扩展 9/9（run `2870c3e4…`） | 发布判定 |

## 三条关键对应关系

1. **当前数据库**：`latest.json` 指向 `data/state/runs/677a780d3ecc/events.sqlite`，不是固定的 `data/state/events.sqlite`。门禁按 run_id 找到该库并以只读方式打开。
2. **评价对应索引**：测试评价记录的 `index_version=e6a6b9a7…` 与当前 `knowledge.manifest.json` 相同，题集哈希 `80ca8013…`、代码哈希 `f26a8edf…`、冻结记录 `f94fd370…` 均一致。
3. **HTTP 对应索引**：20 请求记录的 health 与每条响应都使用 `e6a6b9a7…`，`data_version=386bb12f…`，统计哈希 `d9d4eb24…`，与当前索引和统计快照一致。

## 两条数据域

- 事件域：原始 JSONL → silver Parquet → SQLite → Gold 统计。第九项 `silver_lineage` 检查这一段。
- 规则域：虚构规则 `documents.jsonl`（`386bb12f…`）→ 词法索引（`e6a6b9a7…`）→ 评价与服务。`artifact_integrity` 检查这一段。

两个域在 HTTP 服务层汇合，但版本彼此独立：规则源哈希与 silver 哈希不同，不能用其中一个替代另一个。
