# AI 使用记录（实验 07）

学号：2410311322　姓名：陶志杰　实验：07

## 1. 使用了什么

AI 助手（TraeCode / Trae AI）用于：

- 解释 FastAPI 与 Uvicorn 的启动关系、`AskRequest` 的 Pydantic 校验流程、中间件计时与异常处理。
- 协助编写取证脚本（按顺序发送真实 HTTP 请求、读取 `/metrics`、核对哈希），并检查脚本输出是否与预期一致。
- 协助排版 Word 报告（字体、行距、表格列宽、图片尺寸）与整理证据索引。

## 2. 本人完成并核对的部分

- 运行前预测稿 `submissions/lab07/预测原稿.md`。
- 在本机启动、停止、重启 Uvicorn 服务，实际发送全部请求。
- 白名单改动（`coursekit/service.py` 第 101 行）与 `changes/whitelist.diff`。
- 缓存容量 256→2→256 的临时观察与恢复，包括 A/B/C/A 与 A/B/A/C/A 序列的执行。
- 报告中全部数字均来自 `outputs/lab07/evidence/` 的实际 JSON，逐个对照过；哈希由文件实际计算。

## 3. 没有做的事

- 没有生成或修改任何日志、哈希、截图；截图由 Edge 无头浏览器直接渲染证据 HTML 得到。
- 没有使用 Docker 容器路径；`deployment_status.md` 已如实标注。
- 没有把实验 06 的模型时间混入本次 HTTP 指标。
