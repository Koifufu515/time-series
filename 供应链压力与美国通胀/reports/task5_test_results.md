# 论文重构验收记录

## 单元测试

运行环境为 Python 3.10.11、numpy 2.2.6、pandas 2.3.3、scipy 1.15.3、statsmodels 0.14.6、scikit-learn 1.7.2、matplotlib 3.10.8。执行了全部 33 项既有测试，33 项通过，失败、错误和跳过均为 0。

```bash
python3 -m unittest discover -s code -v
```

```text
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
Ran 33 tests in 0.771s

OK
```

## 论文复现与排版

- 运行 `python3 code/task3_report.py` 后，Markdown 和 PDF 与交付文件逐字节一致。PDF 使用 Typst 0.15.1 生成。
- 相对基础提交 `146807795bba39e8a083403062cc6660d5dc8ec4`，原始数据、预测 CSV、统计检验结果、估计代码和原图路径无差异。
- PDF 共 19 页，六章正文跨 PDF 第 2–16 页。逐页渲染核对图表、公式、字体和分页。正文 13 pt，抽查连续中文正文的基线间距约 26.7 pt。
- Markdown 与 PDF 的 14 张表中，272 个小数按出现顺序一致。六章编号和十条公式编号连续。复核了主规格 RMSE 改善率、Holm 校正 p 值、随机森林 3 个月 RMSE 和三组共同样本量。
