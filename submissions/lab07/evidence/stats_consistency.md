# 统计一致性核对（实验 07）

核对对象：`data/gold/realtime_service.json`（实验 04 的增量汇总产物）。
核对时间：2026-11-12 10:50（本机时间，证据中的 captured_at 为 UTC）。
核对进程：run_id `ce9d2271f54944c2ac2aaafbb57c3adf`。

## 1. 磁盘文件

文件 SHA256：

```
d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c
```

文件内容（rows）：

| service | requests | input_tokens | output_tokens |
|---|---:|---:|---:|
| assistant | 14009 | 12633388 | 4310320 |
| batch | 2023 | 1816567 | 616515 |
| search | 3970 | 3568992 | 1219714 |

## 2. 直接统计接口 `/stats`

- 证据：`ce9d2271f54944c2ac2aaafbb57c3adf-stats-fa39f5bd3e8e.json/.html`
- 响应字段 `data_version`：`d9d4eb24264819b20d5e64a86138b075df3efb0664a677c7a507e9b6d9f5466c`
- `rows`：与磁盘文件逐字段相等（脚本比较结果为 True）
- `index_version`：`e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb`
- `knowledge_data_version`：`386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b`

## 3. 问答接口的固定统计工具

请求：`{"question": "查看平台请求统计", "role": "public"}`

- 证据：`ce9d2271f54944c2ac2aaafbb57c3adf-ask-d93546540b9b.json/.html`
- 响应字段 `tool`：`service_stats`
- `data_version`：与磁盘 SHA256 相同
- `rows`：3 条，与 `/stats` 和磁盘文件相等
- `citations`：空数组。统计路径不经过检索，不产生文档引用

## 4. 三处一致的结论

| 位置 | data_version / 哈希 | rows |
|---|---|---|
| 磁盘文件 | d9d4eb24…5466c | assistant / batch / search 三行 |
| GET /stats | d9d4eb24…5466c | 同上，相等 |
| POST /ask（service_stats） | d9d4eb24…5466c | 同上，相等 |

`stats_payload()` 对同一份字节流只读取一次，先算 SHA256，再用同一份字节解析 JSON，避免"算哈希读一次、取数据再读一次"造成的两次读取不一致。

`health` 与每次请求都会先加载索引；索引中的 `stats_sha256` 必须等于当前统计文件哈希，否则返回 409（统计快照与索引不一致）。因此统计接口不会把旧快照当作当前值返回。

## 5. 两条数据路线

规则路线（问答）：

```
虚构规则记录 → 可见性/版本过滤 → data/indexes/knowledge.json
（source_sha256 = 386bb12f…5b47b）→ answer() 检索 → /ask 的 answer 与 citations
```

统计路线（工具）：

```
合成服务事件 → 清洗 Parquet → 实验 04 SQLite 与增量汇总
→ data/gold/realtime_service.json（d9d4eb24…5466c）→ stats_payload()
→ /stats 与 /ask 的 service_stats
```

两条路线只在 HTTP 服务层汇合：规则问答的 `data_version` 是知识源文件哈希（386bb12f…），统计工具的 `data_version` 是统计文件哈希（d9d4eb24…）。模型或摘录器不参与统计数字的生成，避免让生成器"猜数字"。
