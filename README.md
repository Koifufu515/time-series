# 全球供应链压力能否改善美国商品通胀预测？

时间序列课程项目。用 1997-09 至 2026-09 的月度数据，比较只使用商品通胀历史的 AR，与额外使用当期 GSCPI 水平的 ARX。目标为美国商品 PCE 非年化月环比，采用观测月索引的伪样本外预测。

| 预测期限（月） | AR 阶数 | 配对预测数 | ARX 的 RMSE 改善 | MAE 改善 | Clark–West Holm p |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 | 168 | 5.70% | 7.69% | 0.0050 |
| 3 | 1 | 164 | 7.87% | 5.78% | 0.0281 |
| 6 | 1 | 158 | 5.70% | 1.18% | 0.0337 |

固定 180 条训练记录的滚动窗保留三个期限的 RMSE 改善。改用 GSCPI 月差时，三个期限均无 RMSE 改善。分期误差改善主要见于 2020 年起的评价样本。

## 文件与版本

- [English report (PDF)](供应链压力与美国通胀/reports/final_report_en.pdf) · [English manuscript (Markdown)](供应链压力与美国通胀/reports/final_report_en.md)
- [中文报告 PDF](供应链压力与美国通胀/reports/final_report.pdf) · [Markdown](供应链压力与美国通胀/reports/final_report.md) · [模型配置](供应链压力与美国通胀/reports/ar_arx_model_config.md)
- [课程检查表](供应链压力与美国通胀/reports/final_checklist.md) · [汇报交接](供应链压力与美国通胀/reports/presentation_brief.md) · [独立实证审计](供应链压力与美国通胀/reports/final_audit.md) · [最新验收记录](供应链压力与美国通胀/reports/final_test_results.md)
- [预测](供应链压力与美国通胀/data/processed/ar_arx_forecasts.csv) · [误差与改善率](供应链压力与美国通胀/data/processed/ar_arx_metrics.csv) · [Clark–West 与 Holm](供应链压力与美国通胀/data/processed/ar_arx_cw.csv)
- 项目目录内，`code/` 存脚本、模板和测试，`data/raw/` 存原始快照，`data/processed/` 存结果表，`figures/` 存图，`参考文献/` 存参考资料。本版的预测产物带 `ar_arx_` 前缀。原四模型报告、配置和验收记录见 [历史提交](https://github.com/Koifufu515/time-series/commit/50466b7e5dac108217459f4d2e57151698ba21b5)。部分历史代码仍提供共用计算与排版逻辑，原预测和图表供历史复现与回归测试使用。

## 复现

需要 Python 3.10 和 Typst。最终 PDF 使用 `code/xmu_thesis/` 中的厦大毕业论文 Typst 版式，正文宋体与黑体标题使用 SimSun、SimHei，封面使用 KaiTi，西文使用 Times New Roman。macOS 生成器会从已安装的 Microsoft Word 读取中文字体。以下命令从仓库根目录起步，将数据处理重跑写入临时目录，保留已验收的原始快照和既有输出。

~~~sh
cd '供应链压力与美国通胀'
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r code/requirements-task2.txt
audit_dir=$(mktemp -d)
mkdir -p "$audit_dir/data"
cp -R data/raw "$audit_dir/data/raw"
python3 code/prepare_data.py --root "$audit_dir"
cmp "$audit_dir/data/monthly.csv" data/monthly.csv
python3 code/task1_eda.py --root "$audit_dir"
for name in monthly_task1 task1_descriptive task1_stationarity task1_gscpi_leads; do
  cmp "$audit_dir/data/processed/$name.csv" "data/processed/$name.csv"
done
python3 code/ar_arx_forecast.py
python3 code/ar_arx_report.py
python3 code/ar_arx_timing.py
python3 code/final_timing_audit.py
python3 code/ar_arx_report_en.py
python3 code/final_audit.py
python3 -m unittest discover -s code -v
~~~

## 课程提交

在 [课程要求原件](2026Project.pdf) 指定时间前填写封面、4–6 位成员的实际贡献和 AI 使用后的人工核验记录，准备报告、代码与数据 ZIP，并完成现场汇报。经小组确认后可用 `git archive --format=zip --output=../time-series-course-submission.zip HEAD` 导出提交材料。
