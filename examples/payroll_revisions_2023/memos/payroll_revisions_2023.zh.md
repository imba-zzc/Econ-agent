# 非农就业修订与 2023 年劳动力市场叙事

## 执行摘要
本文评估非农就业数据修订是否会改变 2023 年劳动力市场叙事。工作流比较 latest PAYEMS 与两个 vintage snapshots。重点不是简单画出修订，而是展示为什么实时宏观分析必须保留“当时可见的数据”。

## 核心结论
非农就业数据修订会改变我们对劳动力市场降温速度的判断。若要判断 2023 年就业增长是保持韧性还是正在放缓，应比较 vintage data 和 latest data，而不是只看最终修订后的路径。

## 使用数据
下载日期：2026-06-02。

- PAYEMS_latest：全部非农就业；千人；月度；季调；source=offline_sample
- PAYEMS_vintage_2023-07-01：全部非农就业；千人；月度；季调；source=offline_sample_vintage:2023-07-01
- PAYEMS_vintage_2024-04-01：全部非农就业；千人；月度；季调；source=offline_sample_vintage:2024-04-01

使用的转换：

- 比较 latest PAYEMS 与两个 vintage snapshots。
- 因为研究问题关注数据修订，所以重点比较水平路径。

## 修订读数
- Latest 与早期 vintage 的终点差异用于衡量实时数据与最终数据之间的偏离。
- Latest 与较晚 vintage 的终点差异用于判断后续修订是否已经接近最终路径。
- Manifest 中记录了 vintage dates，便于审计 memo 是否使用实时数据而不是最新数据。

## 研究设计
这个 workflow 比较 PAYEMS 在不同 vintage 下的水平路径。对于“数据修订是否改变叙事”这类问题，研究对象不是最终历史路径本身，而是预测者和政策制定者在当时能看到什么。生产版本还应比较不同 vintage 下的月度增量和三个月平均就业增长。

## 证据
1. 2023 年较早 vintage 与之后 vintage 所呈现的就业路径并不完全相同。
2. 最新数据可能平滑或修正政策制定者和预测者在实时环境中看到的路径。
3. 对修订敏感的问题应在 tool trace 中保留 `realtime_start` 和 `realtime_end`。
4. Artifact manifest 明确记录 vintage dates，因此可以审计结论是否建立在实时数据上。

## 图表
- `charts/payroll_revisions.svg`：latest 与 vintage PAYEMS 路径。

## 解释
这个案例的关键宏观含义是程序性的：如果问题是“当时知道什么”，就不能只用最新数据回测。涉及实时判断时，vintage data 是必要的。否则，研究者可能会把后来修订后的平滑路径误认为当时已经清楚的劳动力市场走势。

## 稳健性检查
- 将 PAYEMS 修订与失业率、劳动参与率和总工时一起比较。
- 按 vintage 计算三个月平均就业增长，避免过度解读单月数据。
- 区分 benchmark revisions 和 monthly revisions 的影响。
- 判断修订改变的是劳动力市场降温的方向、幅度，还是时间点。

## 限制
- Vintage data 和 latest data 可能因月度修订和 benchmark revisions 而不同。
- 除非启用 live ALFRED retrieval 并配置 `FRED_API_KEY`，否则本示例使用紧凑的离线观测值。
- 非农就业是 establishment survey 估计，应与其他劳动力市场指标一起使用。

## 下一步
1. 加入不同 vintage 下三个月平均 payroll growth 的表格。
2. 对比 establishment survey payrolls 与 household survey employment。
3. 围绕重要 payroll revision release 做 event-study 视图。

## 来源
- FRED/ALFRED 兼容序列 ID：PAYEMS。
- 研究问题：Did payroll revisions change the 2023 labor-market narrative?

