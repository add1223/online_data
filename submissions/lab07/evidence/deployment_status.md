# 部署状态与迁移说明（实验 07）

## 1. 环境

| 项目 | 实测值 |
|---|---|
| 学号 / 实验编号 | 2410311322 / 07 |
| 日期 | 2026-11-12 |
| 操作系统 | Windows-11-10.0.26200-SP0 |
| Python | 3.12.9（虚拟环境 D:\mumu\work\.venv） |
| 工作目录 | D:\mumu\work |
| BDP_ROOT | 未设置（null），程序按默认值取 D:\mumu\work |
| 数据目录 | D:\mumu\work\data |
| 输出目录 | D:\mumu\work\outputs |
| 监听地址 | 127.0.0.1:8000（仅本机回环） |
| 服务进程 | uvicorn 运行 coursekit.service:app（进程号随重启变化，以 /health 为可用性判据） |
| 索引版本 | e6a6b9a795a122df0ffa6598e7e4a1bd7de93ab3a08c29f1f0dfb50f6c69c5eb |
| 数据版本 | 386bb12fb56fb2ed0e7e503fb640b73a497ebc04f72a31a152aa82cee0f5b47b |
| Docker CLI | 已安装（C:\Program Files\Docker\Docker\resources\bin\docker.EXE），本章未使用容器路径 |

证据：`6d05026fb5074065a134e8de67bc44e1-deployment-status.json/.html` 与 `8d6350066e4f4ba692be429caf02e98e-capacity-restored.json/.html`。

## 2. 启动命令与两个终端

终端 A（保持运行）：

```powershell
$env:PYTHONUTF8 = '1'
$env:BDP_EXPERIMENT_ID = '07'
.\.venv\Scripts\python.exe -m uvicorn coursekit.service:app --host 127.0.0.1 --port 8000
```

终端 B（发送请求、运行测试脚本）。需要两个终端的原因：终端 A 的 uvicorn 是前台阻塞进程，命令不返回而是在等待连接；只有另开一个终端才能同时发送 curl/Invoke-RestMethod 请求。浏览器只是客户端，关闭浏览器不会停止终端 A 的服务。

`BDP_EXPERIMENT_ID=07` 让服务把每次真实响应的证据写入 `outputs/lab07/evidence/`。服务端把每个响应（包括 422）保存为一份 coursekit.run JSON 与同名 HTML，run_id 按服务进程固定，stage 带 12 位随机后缀，避免同名的上一次响应被覆盖。

## 3. 进程、路径与端口

- 进程：Python 进程内运行 FastAPI 应用，Uvicorn 负责监听端口与 ASGI 调度。文件存在不等于服务启动，只有 `Uvicorn running on http://127.0.0.1:8000` 且 `/health` 返回 ready 才算可用。
- 地址与端口：宿主机回环 127.0.0.1:8000。运行时用 `Get-NetTCPConnection -LocalPort 8000 -State Listen` 核对 LocalAddress 为 127.0.0.1，且端口处于监听状态。进程号每次重启都会变，本报告不把 PID 作为验收依据。
- 路由：`/health`、`/ask`、`/stats`、`/metrics`、`/docs`、`/evidence`，以及下载证据的 `/evidence-files/{filename}`。路由不是磁盘文件。
- 路径：`BDP_ROOT` 未设置时，`common.py` 以项目根 D:\mumu\work 为基准定位 data 与 outputs。容器路径下必须显式设置 `BDP_ROOT` 指向容器内挂载点，否则会去找不存在的 Windows 绝对路径。

## 4. 身份与权限边界

`/health` 返回 `authentication=simulated_role_loopback_only`。请求体中的 role 由客户端自报，任何能访问该端口的人都能声称 internal；文档过滤与缓存隔离是真实执行的算法，但身份来源只适合本机教学。真实部署必须把认证放在服务端（例如网关校验令牌后注入角色），不能信任请求体里的 role。

服务只绑定 127.0.0.1，不开放到公网或共享网络。

## 5. 容器路径（本章未使用）

Dockerfile 与 compose.yaml 在仓库根目录，本章未构建镜像、未启动容器，因此不提供 ps/health 的容器证据，也不把容器结果混入本章的 20 请求数据。若走容器路径，需要说明的差异是：

- 镜像：只读模板，包含应用代码与 Linux 依赖；容器：由镜像启动的进程。
- 挂载：compose 把 `./data` 只读挂载到 `/workspace/data`，输出目录挂到宿主机 `outputs/container`。
- 端口：容器内 Uvicorn 绑定 0.0.0.0 是为了接收容器网络转发，宿主机映射仍是 `127.0.0.1:8000:8000`，不是公网开放。
- 路径：容器内必须设置 `BDP_ROOT=/workspace`。

这些是设计层面的说明，不是本章实测结论。

## 6. 故障与恢复

非法 role 的请求：

```json
{"question": "学生配额是多少？", "role": "administrator"}
```

- 状态 422，`detail` 为 Pydantic 的 literal_error，指出 role 只能是 public 或 internal。
- `/metrics` 的 errors 由 0 变为 1，requests 由 32 变为 34。
- 服务进程没有退出，随后把 role 改回 public 的同一问题返回 200，errors 保持 1，requests 变为 36。

详见 `invalid_request.txt` 与截图"非法请求 422""恢复请求"。另有一条版本故障路径（源文件变化导致 409）已在实验 05 验证；`ask_payload()` 每次先 `current_index()` 校验再查缓存，就是为了避免旧缓存先于版本校验返回。
