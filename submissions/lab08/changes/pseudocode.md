# silver_lineage 设计伪代码（实现前）

```text
函数 silver_lineage_check(manifest_path?, parquet_path?, latest_path?):
    默认路径：
        manifest = DATA/manifests/silver.json
        parquet  = DATA/silver/events.parquet
        latest   = DATA/state/latest.json
    manifest = read_json(manifest)
    latest   = read_json(latest)
    actual   = sha256(parquet)

    如果 actual != manifest.silver_sha256:
        抛出 ValueError("Parquet 哈希与 silver manifest 不一致，需重跑清洗与下游")

    如果 latest.source_sha256 != actual:
        抛出 ValueError("latest.json 指向旧 silver，实验 04 未重跑")

    rows = parquet.read_table(parquet).num_rows
    如果 rows != manifest.rows:
        抛出 ValueError("行数与 manifest 不一致")

    返回 evidence：
        actual, manifest.silver_sha256, latest.source_sha256,
        rows, manifest.rows, contract_version, latest.run_id

在 lab08 的检查列表末尾追加：
    ("silver_lineage", silver_lineage_check)
保留前八项，total_checks 由 8 变为 9。
```

## 为什么放在这三处比较

- 第一处证明 Parquet 字节与 silver manifest 是同一版本；只改 Parquet 不重跑下游时在这里失败。
- 第二处证明实验 04 的 latest 指针确实消费了这份 silver；manifest 更新但 04 未重跑时在这里失败。
- 第三处防止 manifest 与文件行数不一致，覆盖“哈希相同但记录数被改”的配置错误。
