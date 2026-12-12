# 两模型最终版验收记录

## 运行环境与命令

Python 3.10.11。主要依赖为 numpy 2.2.6、pandas 2.3.3、scipy 1.15.3、statsmodels 0.14.6、scikit-learn 1.7.2、matplotlib 3.10.8。PDF 引擎为 typst 0.15.1 (unknown commit)。

```sh
audit_dir=$(mktemp -d)
mkdir -p "$audit_dir/data"
cp -R data/raw "$audit_dir/data/raw"
python3 code/prepare_data.py --root "$audit_dir"
cmp "$audit_dir/data/monthly.csv" data/monthly.csv
python3 code/task1_eda.py --root "$audit_dir"
for name in monthly_task1 task1_descriptive task1_stationarity task1_gscpi_leads task1_acf_pacf; do
  cmp "$audit_dir/data/processed/$name.csv" "data/processed/$name.csv"
done
python3 code/ar_arx_forecast.py
python3 code/ar_arx_report.py
python3 code/final_audit.py
python3 -m unittest discover -s code -v
```

数据重跑输出：

```text
946 months exported, 349 in the common window
Task 1: 349 months, 22 ADF/KPSS rows, 54 lead correlations
Rebuilt data and 5 EDA CSVs are byte-identical.
```

## 验收结果

- 原始数据与历史实验文件保持原样。临时目录重跑复得 946 个月的月度表、349 个月的共同区间，与现存月度 CSV 逐字节一致，五份描述性分析 CSV 也逐字节一致。
- 主规格共 168、164、158 个配对预测，AR 阶数依次为 2、1、1。按目标日期比较 AR 与 ARX 的训练元数据完全一致，恢复 2025-10、2025-11 两个旧版跳过的预测起点。
- 测试逐起点核对训练标签截止；更改各期限起点后的输入和标签后，已生成预测与选阶结果保持一致。独立复算 RMSE、MAE、ME、改善率、Clark–West 方向、日历 HAC 与 Holm 校正。
- 三份新预测与统计 CSV、两张新图、配置文档、Markdown 和 PDF 重跑后逐字节一致。
- PDF 按厦大毕业论文 Typst 模板重新生成，共 18 页，全部逐页渲染检查。A4 边距为上 30 mm、下 25.4 mm、左右 31.7 mm。正文为 12 pt，抽查基线间距为 18 pt。核对中英文摘要和目录的 I–IV 罗马页码、六章单独起页、正文从 1 开始、跳转目录、分章图表和公式编号。确认已嵌入 SimSun、SimHei、KaiTi 和 Times New Roman。Markdown 与 PDF 的 8 张表的 150 个小数按顺序一致。封面保留课程名称、题目和小组成员栏。参考文献共 11 篇，正文右上角编号均核对跳转至对应文献条目。
- 单元测试 38 项通过、0 失败、0 错误、0 跳过。

独立实证复算及逐行对账见 [最终审计](final_audit.md)。

## 单元测试实际输出

```text
test_dates_pairs_and_exact_training_rows (test_ar_arx_forecast.FinalForecastTests) ... ok
test_features_and_target_in_calendar_order (test_ar_arx_forecast.FinalForecastTests) ... ok
test_future_data_changes_cannot_affect_the_current_forecast (test_ar_arx_forecast.FinalForecastTests) ... ok
test_main_restores_missing_control_months_and_orders (test_ar_arx_forecast.FinalForecastTests) ... ok
test_metrics_and_cw_independently_from_csv (test_ar_arx_forecast.FinalForecastTests) ... ok
test_all_candidate_rates (test_prepare_data.AuditTests) ... ok
test_calendar_and_source_values (test_prepare_data.AuditTests) ... ok
test_calendar_gap_does_not_become_one_month_change (test_prepare_data.AuditTests) ... ok
test_duplicate_month_stops_processing (test_prepare_data.AuditTests) ... ok
test_calendar_and_preservation (test_task1_eda.Task1Tests) ... ok
test_cross_correlation_direction_counts_and_windows (test_task1_eda.Task1Tests) ... ok
test_diagnostics_record_inputs_and_lags (test_task1_eda.Task1Tests) ... ok
test_fisher_excess_kurtosis_matches_independent_estimator (test_task1_eda.Task1Tests) ... ok
test_missing_does_not_bridge_the_gap (test_task1_eda.Task1Tests) ... ok
test_report_fingerprints_task0_snapshot (test_task1_eda.Task1Tests) ... ok
test_transforms_use_only_current_and_past_calendar_values (test_task1_eda.Task1Tests) ... ok
test_aic_and_cv_use_initial_rows_with_calendar_gap (test_task2_forecast.ForecastTests) ... ok
test_clark_west_direction_and_one_sided_tail (test_task2_forecast.ForecastTests) ... ok
test_clark_west_hac_reaches_h_minus_one_for_each_horizon (test_task2_forecast.ForecastTests) ... ok
test_clark_west_hac_uses_calendar_pairs_across_gaps (test_task2_forecast.ForecastTests) ... ok
test_clark_west_squared_forecast_difference_adjustment (test_task2_forecast.ForecastTests) ... ok
test_delivered_forecasts_have_common_dates_and_traceable_training (test_task2_forecast.ForecastTests) ... ok
test_dm_uses_calendar_lags_and_squared_error_direction (test_task2_forecast.ForecastTests) ... ok
test_forecast_direction_and_history (test_task2_forecast.ForecastTests) ... ok
test_future_mutation_cannot_change_fit_or_origin_features (test_task2_forecast.ForecastTests) ... ok
test_pairing_rejects_misaligned_forecasts (test_task2_forecast.ForecastTests) ... ok
test_target_month_controls_period_and_metric_sign (test_task2_forecast.ForecastTests) ... ok
test_training_cutoff_and_missing_months (test_task2_forecast.ForecastTests) ... ok
test_cw_pairs_by_calendar_lag_across_missing_month (test_task3_robustness.RobustnessTests) ... ok
test_expanding_inference_matches_task2_1_exactly (test_task3_robustness.RobustnessTests) ... ok
test_headline_target_changes_both_history_and_response (test_task3_robustness.RobustnessTests) ... ok
test_holm_is_separate_by_family (test_task3_robustness.RobustnessTests) ... ok
test_holm_matches_statsmodels_with_unsorted_ties (test_task3_robustness.RobustnessTests) ... ok
test_report_renders_tables_from_results (test_task3_robustness.RobustnessTests) ... ok
test_reported_metrics_and_cw_recalculate_from_saved_predictions (test_task3_robustness.RobustnessTests) ... ok
test_stored_forecasts_share_dates_and_respect_training_windows (test_task3_robustness.RobustnessTests) ... ok
test_subperiod_pairs_use_target_month (test_task3_robustness.RobustnessTests) ... ok
test_transformed_gscpi_drops_first_month_and_uses_only_past (test_task3_robustness.RobustnessTests) ... ok

----------------------------------------------------------------------
Ran 38 tests in 1.577s

OK
```

## 研究与课程待办

观测月与历史实际发布日期并不等同。仍需重建首次发布版本和历史可用信息集后才可评价严格实时表现。小组须填封面、个人实际贡献与 AI 使用后的人工复核记录，并在汇报前提交课程材料。


## GSCPI timing extension

Run from the project directory.

```sh
python3 code/ar_arx_timing.py
python3 code/final_timing_audit.py
python3 -m unittest discover -s code -v
python3 code/ar_arx_report_en.py
```

The suite passed 42 tests, including the original 38 and four timing tests covering sample masks and calendar offsets, paired rows and cutoffs, future-data invariance, and independent metric and inference calculations. The separate audit reconstructed 3,848 forecast records. The English PDF has 27 pages, with a single-page contents and the new Section 5.3 and Table 5.2. Original forecast artifacts and the Chinese report match the specified baseline.
