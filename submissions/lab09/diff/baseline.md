# 与课程基线的差异

- 基线提交：`da2a3e4`（实验 08 完成时的本地提交）
- 修改文件：`coursekit/service.py`
- 新增目录：`project/`（本人代码、配置、边界数据、验收题集、测试）
- 未修改：`coursekit/intelligence.py`、`coursekit/governance.py`、课程数据与索引

## service.py 改动

1. 新增 `diagnosis_payload()`：读取 `data/project/service_metrics.json` 与清单，校验哈希、latest run_id、数据库字节，解析规则引用。
2. `/ask` 白名单新增固定短语 `查看服务成本诊断`；缓存键使用诊断版本。
3. 新增 `GET /diagnosis` 路由。
4. `/health` 增加 `diagnosis_version` 字段。
5. 仅新增 `pathlib.Path` 导入；原有统计、问答、缓存、证据保存逻辑不变。

完整 diff 见 `service.diff`，修改后的源码见 `service_after.py`。

## 新目录复建限制

课程 `latest.json` 的 `database` 字段是绝对路径。新目录复制数据后，需要把该字段改写为新目录中 `data/state/runs/<run_id>/events.sqlite` 的绝对路径；`project/rebuild_check.py` 已演示这一改写，并验证聚合与标记不变。
