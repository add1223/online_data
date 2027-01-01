# 综合项目 README（学号 2410311322，项目 09）

仓库：https://github.com/add1223/online_data

固定版本：仓库 tag `submission-2026-12`（commit 以该 tag 指向为准）；课程代码基线为实验 08 提交 `da2a3e4`，修改过的课程代码副本随包放在 `coursekit/`。

提交清单声明的报告为 `项目报告.md`；同目录另有导出的 `实验09报告_2410311322.pdf` 与可编辑的 `陶志杰-实验9-2410311322.docx`。

## 1. 项目解决的问题与已完成范围

维护者调用一条固定请求，查看模拟服务中哪个服务的错误率超过 4%、模拟成本是多少，并得到现行规则引用。已完成：诊断数据产品、受控 HTTP 工具、12 项验收、20 请求负载、快照缺失故障与恢复、新目录复建。未完成：真实认证、分布式 exactly-once、模型路径、容器部署。

## 2. 环境

- Windows 11，16 GB 内存，CPU
- Python 3.12.9，课程虚拟环境 `.venv`
- 依赖：课程 `requirements.txt`（含 fastapi、uvicorn、pyarrow、numpy、httpx 等）
- 不依赖大模型或 Docker

## 3. 安装依赖

```powershell
.\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

## 4. 输入

项目复用课程前序产物：`data/raw`、`data/silver`、`data/state`、`data/indexes`、`data/gold`、`data/manifests`、`outputs/lab06`、`outputs/lab07`。若这些产物缺失，按课程 README 依次运行 `identity`、`seed`、`lab01`—`lab08`。不要删除已有 data；先检查 `data/state/latest.json` 与索引版本。

## 5. 构建与验收

```powershell
# 1. 生成诊断快照与清单
.\.venv\Scripts\python.exe .\project\build_metrics.py

# 2. 边界数据手算对照
.\.venv\Scripts\python.exe .\project\verify_boundary.py

# 3. 单元测试
.\.venv\Scripts\python.exe -m unittest project.tests.test_core -v

# 4. 串行与列式对照
.\.venv\Scripts\python.exe .\project\benchmark_metrics.py

# 5. 增量重复/失败/回滚
.\.venv\Scripts\python.exe .\project\replay_probe.py

# 6. 开发集与冻结后的测试集
.\.venv\Scripts\python.exe .\project\evaluate_acceptance.py dev
.\.venv\Scripts\python.exe .\project\freeze.py
.\.venv\Scripts\python.exe .\project\evaluate_acceptance.py test
```

成功判断：build 打印 `flagged_services: ["search"]`；boundary 打印 `passed: true`；benchmark 打印 `results_equal: true`；replay 打印 `all_checks_passed: true`；dev 6/6；test 11/12（t08 已知误接受）。

## 6. 启动服务

```powershell
$env:PYTHONUTF8 = '1'
$env:BDP_EXPERIMENT_ID = '09'
.\.venv\Scripts\python.exe -m uvicorn coursekit.service:app --host 127.0.0.1 --port 8000
```

健康检查与诊断：

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health | ConvertTo-Json -Depth 6
Invoke-RestMethod http://127.0.0.1:8000/diagnosis | ConvertTo-Json -Depth 8
$body = @{question='查看服务成本诊断'; role='public'} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/ask -ContentType 'application/json; charset=utf-8' -Body ([System.Text.Encoding]::UTF8.GetBytes($body)) | ConvertTo-Json -Depth 10
```

停止：在服务终端按 Ctrl+C。服务只监听 127.0.0.1。

## 7. 负载与故障

```powershell
.\.venv\Scripts\python.exe .\project\load_test.py
.\.venv\Scripts\python.exe .\project\failure_recovery.py
.\.venv\Scripts\python.exe .\project\rebuild_check.py
```

- load_test：20 条固定请求，结果写 `project/artifacts/load_test.json`。
- failure_recovery：临时改名诊断快照，预期 `/diagnosis` 503，恢复后 200，哈希不变。
- rebuild_check：在新临时目录复制输入并重跑构建/边界/基准/dev 验收。

## 8. 结果位置

- `data/project/service_metrics.json` 与 `.manifest.json`
- `project/artifacts/acceptance_dev.json`、`acceptance_test.json`、`benchmark.json`、`load_test.json`、`freeze.json`
- `outputs/lab09/evidence/`：09 运行 JSON/HTML
- 提交包 `evidence/`、`artifacts/`、`screenshots/`

## 9. 两项改动与 diff

- 改动一：`project/core.py`、`build_metrics.py`（错误率 + 模拟成本数据产品）
- 改动二：`coursekit/service.py`（诊断工具、`/diagnosis`、健康字段、缓存版本）
- diff：`diff/service.diff`，修改后的源码副本 `diff/service_after.py`；基线为实验 08 提交 `da2a3e4`

## 10. 已知限制与恢复

- t08 存在词法误接受；不使用“改题目”解决，见报告分析。
- 诊断快照是派生文件，与数据库事务不是同一原子单元；数据库或费率变化后重跑 `build_metrics.py`，再重启服务（缓存随进程清空）。
- 快照缺失返回 503；哈希或 run_id 不符返回 409；按错误提示重建，不要手改清单。
- role 是教学模拟，不是真实认证。
- AI 使用记录见 `AI使用记录.md`。
