# Project Map

## Repository structure

| Path | Content | Scale |
|---|---|---|
| `projects/btc_strategies/` | BTC 期期/期现/永续套利、统计套利、新币做空、资金费率、订单与对冲、研究图表 | 91 Python files |
| `projects/futu_strategies/` | Futu 股票策略、期权策略、基础工具 | 83 Python files |
| `projects/tiger_strategies/` | Tiger 期权、期货、股票策略与基础工具 | 85 Python files |
| `projects/data_tools/` | 公开行情/合约/资金费率采集、OKX API 工具 | 21 Python files |
| `projects/stock_tools/` | 股票因子/选股工具 | 5 Python files |
| `data_samples/` | 研究图表与杠杆数据样例 | 41 charts / 55 data files |
| `docs/` | 架构、风控、项目地图 | — |

## BTC strategies

| Module | Description |
|---|---|
| `basic_tool/` | 账户、订单、合约查询；交易前最大可交易数量查询 |
| `candlestick_shadow/` | K 线影线分析 |
| `Capital_Cost_Arbitrage/` | 资金成本/资金费率套利 |
| `eLSA/` | 统计/价差类策略分析与实现 |
| `eLSOI/` | 统计/价差类策略分析与实现 |
| `future_future_Arbitrage/` | 期期套利信号、订单、实现 |
| `future_swap_Arbitrage/` | 期现/永续套利、对冲订单、杠杆数据与计算 |
| `short_long_regression/` | 多空回归类策略 |
| `short_new_coin/` | 新币做空策略与实现 |
| `web3_strategy/` | Web3 链上/跟盘策略研究 |
| `research_charts/` | 早期套利/价差研究图表 |

## Futu strategies

| Module | Description |
|---|---|
| `stock/long_line/` | 长线股票策略 |
| `stock/super_up/` | Super Up 股票策略 |
| `stock/super_up_sombrero/` | Super Up Sombrero 策略与数据采集 |
| `stock/volatilityHedge_stratege/` | 波动率对冲策略 |
| `option/straddle_option/` | Straddle 期权策略 |
| `option/weightPrice_stratege/` | 加权价格期权策略 |
| `basic_tools/` | Futu 基础工具 |

## Tiger strategies

| Module | Description |
|---|---|
| `option/company_option_cp_strategy/` | 公司期权 CP 策略 |
| `option/option_hedge_strategy/` | 期权对冲策略 |
| `option/spy_option_cp_strategy/` | SPY 期权 CP 策略 |
| `option/weighPrice_strategy/` | 加权价格期权策略 |
| `futures/CCI指标/` | CCI 指标策略 |
| `futures/Double_future_put/` | 双期货看跌/保护策略 |
| `futures/MA_Rake_Ratio/` | MA 比率策略 |
| `futures/MA指标/` | MA 指标策略 |
| `futures/Magic_nine/` | Magic Nine 策略 |
| `futures/Momentum_breakthrough/` | 动量突破策略 |
| `futures/Trading_Trends_of_Slope_Fitting/` | 斜率拟合趋势策略 |
| `stock/` | 股票跟盘策略与数据过滤 |
| `basic_tools/` | Tiger 基础工具 |

## Data tools

| Module | Description |
|---|---|
| `spider/btc/` | BTC 资金费率、合约数据采集 |
| `spider/stock/` | 股票/期权行情采集 |
| `okex/` | OKX API 工具 |
