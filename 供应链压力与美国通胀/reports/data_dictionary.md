# 数据字典

| 字段 | 含义与单位 | 来源或公式 |
|---|---|---|
| month | 观测月份，YYYY-MM | 统一使用日历月 |
| gscpi | 全球供应链压力指数，相对历史均值的标准差（标准差，官方发布口径） | [官方来源](https://www.newyorkfed.org/research/policy/gscpi) |
| pce_goods_index | 美国 PCE 商品链式价格指数（2017=100，季调） | [官方来源](https://fred.stlouisfed.org/series/DGDSRG3M086SBEA) |
| pce_index | 美国整体 PCE 链式价格指数（2017=100，季调） | [官方来源](https://fred.stlouisfed.org/series/PCEPI) |
| wti_usd_per_barrel | 库欣 WTI 现货月度价格（美元/桶，未季调） | [官方来源](https://fred.stlouisfed.org/series/MCOILWTICO) |
| unemployment_pct | 美国 U-3 失业率（%，季调） | [官方来源](https://fred.stlouisfed.org/series/UNRATE) |
| pce_goods_mom_pct | PCE goods price index 环比候选值，%，非年化 | 100 × (pce_goods_index[t] / pce_goods_index[t−1] − 1) |
| pce_goods_yoy_pct | PCE goods price index 同比候选值，%，非年化 | 100 × (pce_goods_index[t] / pce_goods_index[t−12] − 1) |
| pce_mom_pct | Headline PCE price index 环比候选值，%，非年化 | 100 × (pce_index[t] / pce_index[t−1] − 1) |
| pce_yoy_pct | Headline PCE price index 同比候选值，%，非年化 | 100 × (pce_index[t] / pce_index[t−12] − 1) |

最终预测目标为商品 PCE 非年化月环比，ARX 增加 GSCPI 水平值。WTI、失业率、整体 PCE 和同比字段保留供历史实验与描述性分析复现。
