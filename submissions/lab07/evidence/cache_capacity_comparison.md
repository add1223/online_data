# 缓存容量对照（实验 07）

## 1. 观察设置

只改 `coursekit/service.py` 中一处阈值：`if len(_CACHE) >= 256` 临时改为 `>= 2`。其他代码（权限过滤、缓存键、统计工具）不动。停掉原服务、重新启动后，新进程缓存为空。

两次序列分别在两个新进程上完成，避免上一次的缓存影响下一次：

- 序列一（A/B/C/A）：服务进程 run_id `2aac867e41ca43f8ba50df971ae7cd56`
- 序列二（A/B/A/C/A）：服务进程 run_id `f3cae5dc95a84018988b160ca2e7f201`，客户端取证 run_id `791401516d59452dacb91f246d2b49a5`

三个问题都能合法回答且字面固定：

- A：上传资料前应删除哪些个人信息？
- B：运行日志保留几天？
- C：缓存键应包含哪些信息？

## 2. 手册要求的 A/B/C/A（容量 2）

| 顺序 | 问题 | cache_hit | citations | stage |
|---:|---|---|---|---|
| 1 | A | false | upload@v1:0-70 | ask-749f64856fa6 |
| 2 | B | false | retention@v1:0-57 | ask-c7936923ae61 |
| 3 | C | false | cache@v1:0-69 | ask-46413d66c99b |
| 4 | A | false | upload@v1:0-70 | ask-ad556c0250d3 |

四次全部未命中。第 3 次插入 C 时容量已满，按插入顺序删除了最早的 A；第 4 次 A 只能重新计算。

## 3. A/B/C/A 不能区分 FIFO 与 LRU

这一点需要说清楚：容量为 2 时，A、B 填满缓存后插入 C，无论按"删除最早插入"还是"删除最近最少使用"，被淘汰的都是 A，因为 A 是唯一既最旧又最久未使用的项。因此 A/B/C/A 能观察到容量上限和淘汰行为，但不能证明策略是 FIFO 而非 LRU。

## 4. 区分序列 A/B/A/C/A（容量 2）

在该序列中 A 在 B 之后被再次访问，命中会刷新 LRU 的"最近使用"顺序，但不改变 FIFO 的插入顺序。两种策略从这里开始分叉。

| 顺序 | 问题 | cache_hit | cache_entries | citations | stage |
|---:|---|---|---|---|---|
| 1 | A | false | 1 | upload@v1:0-70 | ask-e1a70079b896 |
| 2 | B | false | 2 | retention@v1:0-57 | ask-fbad653c3b17 |
| 3 | A | true | 2 | upload@v1:0-70 | ask-25a2c5776e23 |
| 4 | C | false | 2 | cache@v1:0-69 | ask-d7da01635a75 |
| 5 | A | false | 2 | upload@v1:0-70 | ask-7461268118db |

关键在于第 3 次与第 5 次：

- 第 3 次 A 命中，说明容量满之前 A 仍在缓存中。
- 第 4 次插入 C 后，第 5 次 A 未命中。

如果策略是 LRU，第 3 次命中会把 A 刷新为最近使用项，第 4 次插入 C 时应淘汰 B，第 5 次 A 仍会命中。实测第 5 次 A 未命中，说明淘汰的是 A，即按插入顺序淘汰最早项，而不是按最近使用时间。该实现是 FIFO。

## 5. 容量只影响命中，不影响答案

对比第 1 次与第 5 次的 A：两次都是 `cache_hit=false`，返回的 `citations` 都是 `upload@v1:0-70`，`refused` 都是 false，`data_version` 与 `index_version` 相同。容量决定的是"是否复用旧结果"，不改变检索、权限过滤和版本校验的结果。

## 6. 恢复默认配置

观察结束后把该行改回 `if len(_CACHE) >= 256`，停止服务并重新启动。恢复记录见 `8d6350066e4f4ba692be429caf02e98e-capacity-restored.json/.html`：

```
L118: if len(_CACHE) >= 256:
```

恢复后的进程 run_id `e497629c81594d3ab2ec2bf9ca32d3a4`，缓存为空。最终 20 请求验收在该进程上执行，run_id `34f9bda178b94c37a6e2509d663ba895`，因此验收数据对应默认容量 256。
