# 最终两模型实证复现审计

审计日期为 2026-11-30。基线为 Git 提交 `9a4e6e8`。重新使用冻结的官方原始文件生成月度数据，在临时目录比较输出。原始数据、旧版预测 CSV 和历史提交保持原样。数据字典及其生成脚本已更新，以反映最终两模型的变量口径。

## 模型、样本与时间索引

| 核验项目 | 复现结果 |
| --- | --- |
| 主模型与特征 | AR 使用当期及历史商品 PCE 月环比，ARX 只增加 GSCPI 当期水平。用独立 OLS 重建每个起点的两模型预测与实际值。 |
| 预测期限 | 标签月为起点加 1、3 或 6 个日历月。目标是该月非年化环比，按冻结的价格指数独立核算。 |
| AIC 和初始训练 | 每个期限和规格用同一批 180 条完整训练记录比较 1 至 6 阶。九组选阶得分与模型配置中的显示精度一致。主规格选到 2、1、1 阶。 |
| 逐期估计与共同样本 | 对每个起点重新估计两模型。逐条核对训练数量、首末训练特征月、最后标签月、目标月及实际值。 |
| 时间泄漏 | 用日历月比较验证所有训练标签不晚于预测起点，扰动起点后的输入与标签后，既有预测与初始选阶不变。历史发布日与首次可见版本仍待重建。 |
| 统计推断 | 按目标日历月独立复算调整损失差，Bartlett HAC 带宽为 0、2、5。单侧右尾对应 ARX 增量预测，Holm 按每个规格内的三个期限分别校正。 |

## 独立复算主结果

复现 2934 条模型预测记录、30 条误差记录、9 项 CW 检验。

| h | N | 阶数 | HAC | AR / ARX RMSE | AR / ARX MAE | AR / ARX ME | RMSE 改善 | MAE 改善 | CW | 单侧 p | Holm p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 168 | 2 | 0 | 0.4119 / 0.3884 | 0.3074 / 0.2837 | +0.0167 / -0.0398 | 5.70% | 7.69% | 2.933 | 0.0017 | 0.0050 |
| 3 | 164 | 1 | 2 | 0.4631 / 0.4266 | 0.3381 / 0.3186 | +0.0293 / -0.0180 | 7.87% | 5.78% | 2.196 | 0.0140 | 0.0281 |
| 6 | 158 | 1 | 5 | 0.4620 / 0.4356 | 0.3382 / 0.3342 | +0.0336 / -0.0528 | 5.70% | 1.18% | 1.828 | 0.0337 | 0.0337 |

## 稳健性与分期

- 月差扩展窗有 167、163、157 个配对预测。三个期限的 RMSE 改善率为 −0.69%、−0.32%、−0.06%，Holm p 均为 1.0000。差分因首月缺测而重新初始化。
- 水平滚动窗维持 168、164、158 个配对预测，每次使用最近 180 条有效训练记录。三个期限的 RMSE 分别改善 4.52%、7.49%、4.95%，Holm p 分别为 0.0044、0.0281、0.0385。六个月 MAE 改善为 −0.18%。
- 以目标月 2020-01 为界，前期配对数为 87、83、77，后期均为 81。后期两种损失在三个期限均改善。分期是描述性比较。
- 预测和稳健性表逐行对账通过。重新生成的预测、误差与推断 CSV 与基线逐字节一致。

## 报告与测试

检查了六章正文、八条编号公式、图表对应、术语和参考文献。实证审计时的课程报告版式为 15 页。现行 PDF 按厦大毕业论文模板重新排版，页数与版式验证见测试记录。八张表的 150 个小数在 Markdown 和 PDF 中按顺序完全一致。保留姓名、学号、课程教师和日期占位符。

全部 38 项单元测试通过。完整数据重跑命令、实测输出和依赖版本见 [测试记录](final_test_results.md)。在同一目录运行以下命令可重建预测和报告，并独立复算。

```sh
python3 code/ar_arx_forecast.py
python3 code/ar_arx_report.py
python3 code/final_audit.py
python3 -m unittest discover -s code -v
```

正式结果见 [最终 PDF](final_report.pdf)、[预测 CSV](../data/processed/ar_arx_forecasts.csv)、[误差 CSV](../data/processed/ar_arx_metrics.csv) 与 [Clark–West CSV](../data/processed/ar_arx_cw.csv)。


## GSCPI timing sensitivity

The four alternatives use one dated GSCPI level each and share the same sample with a re-estimated AR benchmark. Inflation orders are held at 2, 1, and 1. The first complete feature month is December 1997. There are 165, 161, and 155 paired forecasts per timing for the 1-, 3-, and 6-month horizons. See [the experiment configuration](ar_arx_timing_config.md) for the exact bounds and training sizes.

The independent audit uses explicit calendar offsets and statsmodels OLS. It reproduced 3,848 forecast records, including repeated benchmark forecasts, 24 metric rows, and 12 Clark–West tests. It independently reconstructed the right-tailed probabilities, calendar-month Bartlett HAC and one family of 12 Holm corrections. Forecast values and training metadata through a forecast origin were invariant to changes in later data. The original data, main forecasting code, main configuration, and Chinese edition matched the corresponding 32 file objects in GitHub baseline `6e39f6a84c43277413a5476f77c6cd561a8b4711` byte for byte.

The contemporaneous level has the largest RMSE gain at three and six months. At one month the one-month lag has the largest RMSE gain, while the contemporaneous level has the largest MAE gain. The two one-month comparisons using those timings are the only rejections at 5% after adjusting all 12 p-values. Each test compares one timing with the common-sample AR benchmark. It does not compare different timings directly.
