# 策略

按市场分四类：`crypto/` 是 OKX 上的永续和交割合约，`stocks/`、`options/`、`futures/` 是美股（Futu、Tiger 接口）和 A 股。

每个策略一个目录，原来夹在里面的 `analyse/`、`implement/`、`retest/` 等子目录统一拍平了，分析脚本和实盘脚本放在一起。

## crypto/arbitrage — OKX 合约套利

| 目录 | 做什么 |
|---|---|
| `future_swap_arbitrage/` | 永续和交割合约之间的基差套利（期现/永续） |
| `future_future_arbitrage/` | 两个交割合约之间的价差套利（期期） |
| `capital_cost_arbitrage/` | 资金成本 / 资金费率套利 |

### future_swap_arbitrage

- `FS_signal.py`：`premium_rate()` 用两个合约的盘口 ask/bid 算溢价率，`shrink_premium_rate` 是做多 long 腿、做空 short 腿的价差，`expand_premium_rate` 是反方向；`in_signal()` 拿它和 `instid_pair` 里的阈值比，给出 `open shrink` / `open expand` / `waiting for in chance...`；`out_signal()` 看持仓方向和平仓阈值。
- `FS_implement.py`：主循环。合约对和参数写在这个文件顶部（如 `['BTC-USDT-SWAP', 'BTC-USDT-210409', 0.01, -0.1, ...]`，依次是短期标的、长期标的、shrink 进场率、expand 进场率、shrink 出场率、expand 出场率、杠杆、张数等），调 `shrink_in()` / `expand_in()` / `out()` 下单。
- `Hedge_order_operate.py`：双腿下单；`read_position()` / `write_position()` 读写本地持仓记录；`adjust_lever()` 设杠杆。
- `profits_calculate.py`：价差收益计算。
- `premium_analyze_旧版.py`、`hedge副本.py`：更早的分析脚本和副本，留着没删。
- 这份代码现在有几处对不上：`FS_implement.py` 顶部的 import 还是旧包名 `Hedge_Arbitrage.*`，调用 `in_signal` 的参数个数也和 `FS_signal.py` 里的定义不一致；`in_signal` 里 `avail_num = 0` 是个占位，还没接上 `get_max_num()`。详见 `case_studies/crypto_arbitrage/`。

### future_future_arbitrage

- `FFA_signal.py`：期期溢价信号；`caculate_maxNum()` 按权益、仓位、合约面值算最多能开多少张。
- `FFA_order.py`：`shrink` / `expand` 两条腿下单。
- `FFA_implement.py`：`time_monitor()` 定时轮询，`implement()` 执行。
- `get_usdt_future_objects.py`：拉 OKX 上的 USDT 交割合约列表。
- `get_friday.py`、`delivry_contract_match.py`：交割日推算（周五）、交割合约配对。
- `premium_analyze(未拼接交割合约).py`：没拼接交割合约时的旧溢价分析。

### capital_cost_arbitrage

- `CSA_signal.py`：用现货 + 永续合约对冲吃资金费；`adjust_lever_basic()` 分别设两个腿的杠杆。
- `CSA_order_operate.py`、`CSA_implement.py`：下单和执行。
- `history_capital_basic_caculate.py`、`history_capital_circulate_calculate.py`、`now_capital.py`：历史资金费和当前资金费收益的月度计算。

## crypto/signals — OKX 因子信号

| 目录 | 缩写 | 做什么 |
|---|---|---|
| `eLSA/` | elite long/short account ratio | 精英多空账户比，OKX 持仓数据里的因子 |
| `eLSOI/` | elite long/short open interest ratio | 精英多空持仓比 |
| `candlestick_shadow/` | — | K 线上下影线 |
| `short_long_regression/` | — | 涨跌幅排名的反转 |
| `short_new_coin/` | — | 新币做空 |
| `web3_follow/` | — | 链上跟庄（原 `follow_dog_banker`） |

### eLSA

`eLSA1_an1_v1.py` 到 `eLSA5_an1_v1.py` 是同一套数据上改出来的几版规则，一个文件就是一次回测。

- `eLSA1`：单 eLSA 反转做进场信号。
- `eLSA2`：eLSA 连续 n 天低于阈值做空，加上止盈止损、杠杆、仓位。
- `eLSA3`～`eLSA5`：在 eLSA2 基础上改的版本，分段持仓、按名义价值重新建仓、限制最大持仓数（`int(1/pos)`）。
- `eLSA4` 里有 `standard_getR_calculate_v2()` 逐仓收益计算（含手续费、滑点、爆仓），以及 M3、N1 两条过滤规则，规则写在 `case_studies/elite_long_short_ratio/`。

### eLSOI

4 个分析脚本。`eLSOI1` 是"eLSOI 较高 + 当日涨跌幅限制"做多；`eLSOI2` 是它的变体。

### candlestick_shadow

`CS1_analyse_v1.py`：1 分钟 K 线，上影线 > 0.1% 且下影线 < 0.03% 做空（反过来做多），可以再加前一日涨跌幅的条件。

### short_long_regression

`SLR1`、`SLR2`、`SLR4`、`SLR5`、`SLR6`（含 6_an2）。按当日涨跌幅对全市场永续合约排序，跌幅前 N 做多、涨幅前 N 做空，统计次日开盘到收盘收益、最大有利/不利波动。

### short_new_coin

新币做空。`SNC1_an1_v1.py` 顶部写了规则：去掉上市首日，首跌后做空，10 个交易日内有效。`SNC1`～`SNC5` 是几版变体（比如 SNC5 是"一红则空"）。`SNC1_sig.py`、`SNC1_imp.py` 是信号和下单脚本，`c1.py`、`test1.py` 是草稿。

### web3_follow

原 `web3_strategy/follow_dog_banker`。用 1 分钟 K 线找庄家币的砸盘、拉升节奏（`analyse_general1.0.py`、`gentle_strategy3.0~5.0.py`），`implement_banker1.py`、`implement_banker2.py` 是跟单实现。

## stocks — 美股股票 + A 股因子

| 目录 | 来源 | 做什么 |
|---|---|---|
| `futu_super_up/` | Futu | Super Up 策略：爬涨幅榜、筛高涨幅和符合条件的股票 |
| `futu_super_up_sombrero/` | Futu | Super Up 的 Sombrero 版本，用 15 分钟数据 |
| `futu_volatility_hedge/` | Futu | 波动率对冲：`个股研究.py`、`对冲研究.py` |
| `tiger_bollinger/` | Tiger | 布林指标，`daily_spy.py` |
| `tiger_banker_follow/` | Tiger | 庄家股跟盘，`daily_filter.py` / `daily_filter_v.py` 筛选 |
| `tiger_bottom_model/` | Tiger | 底部模型，`底部模型计算.py` |
| `dzh_factor_selection/` | 大智慧 + 腾讯日线 | `FC_analyse.py`：回测大智慧导出的选股列表，算当天、次日开盘收益 |

## options — 美股期权

| 目录 | 来源 | 做什么 |
|---|---|---|
| `futu_straddle/` | Futu | Straddle 跨式期权，`SO_analyse1.02`～`3.01` 五版回测 |
| `futu_weight_price/` | Futu | 加权价格策略：tick 采集（新浪/腾讯/Tiger）、CP 判断、买入回撤、卖出线程、`implement_WS.py` 主流程 |
| `tiger_company_cp/` | Tiger | 个股期权 CP 分析（`analyse_cp_list.py`、`single_analyse.py`、`season_analyse.py`） |
| `tiger_spy_cp/` | Tiger | SPY 期权 CP 分析（`历史cp分析.py`、`月cp分析.py`） |
| `tiger_option_hedge/` | Tiger | 期权对冲：溢价率、买入方式统计 |
| `tiger_weight_price/` | Tiger | 加权价格策略：`get_CP.py`、`execution_module.py`、`implement.py` |

## futures — Tiger 期货

| 目录 | 做法 |
|---|---|
| `tiger_cci/` | CCI 指标，`CCI_signal.py` 里写着 CCI 的公式 |
| `tiger_double_future_put/` | Double future put |
| `tiger_ma_rake_ratio/` | MA_Rake_Ratio，均线比率 + 标准差、相关系数过滤 |
| `tiger_ma_cross/` | MA 均线穿越（上穿/下穿），带 retest 脚本 |
| `tiger_magic_nine/` | Magic Nine |
| `tiger_momentum_breakthrough/` | 动量突破，TP 连续新高/新低 |
| `tiger_slope_fitting/` | 斜率拟合趋势 |

## 共同的约定

- 参数维度大致就那几样：`lever`（杠杆）、`position`（仓位）、`stopProfitR` / `stopLossR`（杠杆后止盈止损）、`amtLmt`（最低成交额）、`mholdN` / `mholdT`（最多持仓数、最长持有天数）。
- 收益口径都是"基准 1"的倍数，比如 `1.02` 是 +2%，`0` 是爆仓亏光。
- 每个脚本的数据路径都是当时本机的绝对路径，换环境要改。
