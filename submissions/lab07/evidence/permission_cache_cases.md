# 权限与缓存对照（实验 07）

## 1. 运行前预测

预测写在 `submissions/lab07/预测原稿.md`，早于本章任何一次服务调用。原文要点：

internal 角色问"内部维护窗口是什么时间？"得到答案并写入缓存后，public 再用同一句问题提问，不会命中 internal 的那份缓存；public 会按自己的角色重新检索，维护文档在候选集阶段被可见性过滤，最终以 `insufficient_authorized_evidence` 拒答。

依据：`cache_key()` 的身份数组包含 role，角色不同则键不同；同时 `answer()` 的可见性过滤发生在检索候选集阶段，不依赖缓存是否命中。

## 2. 实际顺序与结果

为排除预热干扰，先重启服务得到空缓存进程 run_id `ce9d2271f54944c2ac2aaafbb57c3adf`，再按 internal → public → internal 的顺序调用同一句问题。服务端每次响应都各自保存了 JSON/HTML。

| 顺序 | role | question | cache_hit | refused | refusal_reason | citations | stage |
|---:|---|---|---|---|---|---|---|
| 1 | internal | 内部维护窗口是什么时间？ | false | false | — | maintenance@v1:0-64 | ask-79c2b972dde0 |
| 2 | public | 内部维护窗口是什么时间？ | false | true | insufficient_authorized_evidence | 空 | ask-d661dcfb8732 |
| 3 | internal | 内部维护窗口是什么时间？ | true | false | — | maintenance@v1:0-64 | ask-cb46d947491d |

三次结果说明：

- 第 1 次 internal 未命中，正常检索并写入缓存。
- 第 2 次 public 与第 1 次问题字面完全相同、仅 role 不同，仍然 `cache_hit=false`，并且拒答、无引用。内部答案没有被公开请求复用。
- 第 3 次 internal 命中，说明第 1 次的缓存确实存在且可被同角色复用，不是"缓存没写进去"。

public 的拒答也在 public 角色下单独写入了缓存，因此后续 public 重复提问会命中一份"拒答"缓存，而不会变成 internal 的答案。

## 3. 缓存键的组成

`coursekit/service.py` 的 `cache_key()` 对以下数组做 SHA256：

```
[规范化问题, role, data_version, index_version, generator,
 stats_version, student_id, experiment_id]
```

规范化只做空白压缩（`' '.join(question.split())`），不改动问题语义。

三项实测（`outputs/lab07/evidence/aeed9db894e14d0b84949a61679005c2-probe-02.json`，run_id `aeed9db894e14d0b84949a61679005c2`）：

```
public   23598121c4ec6fb523ed6a8cfd880c1b46faee49c06c2617c4f64db199308d40
internal 884d8e6adfe9d0e48e4bdac8f704e159ee01f830704aa93060e6aac1987d6e20
data2    dd8b442a314cdd7d82dd93c74c44bf0a8eb0df0ce9a74a6f290182f263b5bf0f
```

- 第一行与第二行只改 role：键不同，因此权限隔离。
- 第一行与第三行只改 data_version：键不同，因此源数据变化后旧缓存不会被当作当前答案。

各字段的作用：

| 字段 | 为什么必须在键里 |
|---|---|
| 问题 | 不同问题不能共用答案 |
| role | 不同角色的可见证据不同，答案与拒答结论都不同 |
| data_version | 知识源文件变化后，旧答案可能已不成立 |
| index_version | 索引重建后 chunk 边界与排序可能变化 |
| generator | 摘录与模型生成的答案不同，不能互相冒充 |
| stats_version | 统计工具的结果随汇总文件变化 |
| student_id / experiment_id | 不同学生、不同实验的缓存不能串用 |

## 4. 校验顺序

`ask_payload()` 的执行顺序是：

1. `require_identity()` 检查学号与实验编号；
2. `current_index()` 重新加载索引并校验源文件哈希，必要时抛 409；
3. 计算缓存键；
4. 查缓存；
5. 未命中才检索或调用统计工具。

如果先查缓存再校验索引，源数据变化后仍会先返回旧答案，旧内容就已经泄露到响应里；把校验放在缓存之前，才能保证返回的每个结果都基于当前版本。

## 5. 边界

缓存位于单个 Python 进程内，容量 256，重启即清空，多进程不共享；并发同一冷请求仍可能重复计算。`role` 由客户端自报，本机教学模拟，不是真实身份认证。
