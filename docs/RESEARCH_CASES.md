# Three research questions that look easier than they are

Worked examples for people designing or testing the workflow. The responses are deliberately short. The first uses a pinned public repository; the other two use invented data.

## 1. The headline answers a different question

**Question:** “DemoLab 的调研技能让准确率提高了 90% 吗？没有子代理还能用吗？”

These are two different checks. Search **the evaluation description** for the metric and comparison, then inspect **the actual workflow** for what happens without workers. Repeating the same headline on other sites cannot answer either question better.

- In the [pinned README, Performance](https://github.com/google-gemini/demolab/blob/482f4ef68d6faf4daca4443aca7a63d073f8f21d/README.md?plain=1#L22-L27), the team reports judges preferred outputs produced with its skill more than 90% of the time in Gemini 4 evaluations. That fraction describes preferences. It does not measure relative accuracy improvement.
- The [pinned skill, step 2](https://github.com/google-gemini/demolab/blob/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research/SKILL.md?plain=1#L17-L21) has a direct path when workers are unavailable. A documented path does not demonstrate equal quality on another host.

**Answer:** “不是。Gemini 团队报告的是：在 Gemini 4 的盲评中，超过九成的比较里，评审更喜欢用了该技能的结果。这个比例衡量偏好，不是准确率增幅。没有子代理，同一个助手也能按问题逐一查证。换个模型是否也更准，还得做对照。”

**One change that matters:** A local trial of factual correctness could support a new, scoped accuracy claim. It would not change what the original percentage meant.

**Related inventory check:** Search results cannot establish how many skills are in that revision. Inspect the [complete recursive tree](https://api.github.com/repos/google-gemini/demolab/git/trees/482f4ef68d6faf4daca4443aca7a63d073f8f21d?recursive=1) instead. It is not truncated and contains no submodules or symlinks. Three tracked files named `SKILL.md` appear: `deep-research`, `gemini-frontend-design` and `nano-banana-parallax`, each under `skills/`. Their file IDs match the three entries inspected. This result describes that commit, not all Google skills or the state of an installation.

## 2. The reported improvement is real. The causal story is not settled.

**Question:** “报名页改版后，完成率从 66% 涨到 79%，能证明改版有效吗？”

The dashboard counts completed registrations per visitor, with one attempt per visitor. A news post and a weekly report both copy it. Check the underlying counts by visitor status **known before page exposure**, using the same outcome window.

| Visitor group | Old page | New page |
| --- | ---: | ---: |
| First-time | 48/80 = 60% | 11/20 = 55% |
| Returning | 18/20 = 90% | 68/80 = 85% |
| All | 66/100 = 66% | 79/100 = 79% |

Both groups fell by five percentage points. At the old visitor mix, the new rates give 0.8 × 55% + 0.2 × 85% = **61%**. This is a descriptive reweighting, not proof of what would have happened to the same people. Different dates and unmeasured differences can still matter.

**Answer:** “不能。总完成率涨了 13 个百分点，但回访用户占比从 20% 升到了 80%，而新老用户各自的完成率都降了 5 个百分点。按原来的用户构成折算，新版是 61%。这也不能证明新版有害。要判断改版的效果，可以在同一时期，让新用户和回访用户各自随机分配到两版页面，再比较完成率。”

**One change that matters:** If the old and new populations had identical first-time/returning proportions, this particular composition explanation would fail. Other differences would still need checking.

## 3. One input matters until it no longer does

**Question:** “每月处理 1,800 到 2,600 份，升级方案能省钱吗？”

Assume identical service, no switching fee or volume tiers, a recurring extra fee of ¥150/month and exactly ¥0.06 saved per item. The extra monthly cost is **150 − 0.06 × volume**. It ranges from ¥42 more to ¥6 less. The choice changes at 2,500 items, not at the midpoint of the estimate.

**Answer:** “每月正好 2,500 份时打平；超过才省钱。按你给的范围，最多省 6 元，也可能多付 42 元。下一步先看实际月均用量能否超过 2,500 份。”

**One change that matters:** If an enforced limit caps monthly volume at 2,400, upgrading costs at least ¥6 more each month. Exact traffic no longer matters to this cost-only choice. If price tiers or fees emerge, discard the linear calculation and recompute.
