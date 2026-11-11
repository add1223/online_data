# 实验 06 独立改动伪代码

- 学号：2410311322
- 目标：减少无关的第二条证据，同时不误删多来源题需要的来源

## 改动前

```text
evidence ← search(question, role, k) 的前 2 条
citations ← evidence 的 chunk_id
```

## 改动后

```text
SECOND_EVIDENCE_MIN ← 0.20

evidence ← search(question, role, k) 的第 1 条      # 最高命中始终保留
if 命中数 > 1 且 第 2 条的 lexical_cosine ≥ SECOND_EVIDENCE_MIN:
    evidence ← evidence + 第 2 条
citations ← evidence 的 chunk_id
```

## 不变的部分

- search() 的 Top-K 结果与排序不变，改动只发生在证据选择环节。
- 门控阈值仍为 0.13，拒答判定不受影响。
- 引用存在性检查仍按 citations 集合校验。

## 取值依据

- d09 的第二条 upload 分数 0.151696，与“缓存键”无关。
- d02 的第二条 access 分数 0.030328，与“个人信息删除”无关。
- d11 的第二条 cache 分数 0.218563，是回答“缓存如何更新”的必要来源。

取 0.20 可以把前两者剔除、保留后者；代价是该值距 d11 的 0.218563 只有 0.019 余量。
