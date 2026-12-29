# Risk-aware Engineering

我的项目不只关注“产生信号”，也关注交易链路里的风险约束。下面都是代码中真实存在的环节。

## 1. 交易前：限额查询

**文件**：`projects/btc_strategies/basic_tool/Account_message.py`

- 读取账户 API 后调用 `get_maximum_trade_size`，分别查询多头/空头最大可交易数量；
- 把最大可开仓数量作为下单前的约束返回；
- 避免在未确认可交易规模时直接发单。

## 2. 杠杆约束

**文件**：

- `projects/btc_strategies/future_swap_Arbitrage/lever_data/Max_lever_calculate.py`
- `projects/btc_strategies/future_swap_Arbitrage/lever_data/Lever_list_operate.py`
- `projects/btc_strategies/future_swap_Arbitrage/lever_data/`

- 按标的维护杠杆配置；
- 计算/读取最大杠杆；
- 把杠杆数据作为策略执行前的参数约束，而不是固定写死。

## 3. 交易中：对冲与订单管理

**文件**：

- `projects/btc_strategies/future_swap_Arbitrage/Hedge_order_operate.py`
- `projects/btc_strategies/future_future_Arbitrage/FFA_order.py`
- `projects/btc_strategies/future_swap_Arbitrage/FS_implement.py`
- `projects/btc_strategies/basic_tool/Order.py`

包含：

- 对冲订单逻辑；
- 账户/订单接口；
- 持仓与订单状态处理；
- 期现/永续套利的下单与执行链路。

## 4. 模拟/实盘隔离与凭证安全

**文件**：

- `projects/btc_strategies/example/example_real.py`
- `projects/btc_strategies/example/websocket_example_real.py`
- `.env.example`

做法：

- 用 `flag` 参数区分模拟盘/实盘；
- API key、secret、passphrase 不再写死在代码里，统一通过环境变量读取；
- 仓库不保存真实凭据、账户信息或 Cookie；
- WebSocket 示例只保留登录/订阅/交易的代码结构。

## 5. 数据质量是风控前提

**文件**：

- `projects/btc_strategies/basic_tool/spider_contract.py`
- `projects/data_tools/spider/`
- `projects/btc_strategies/future_swap_Arbitrage/lever_data/`

数据采集、清洗、字段整理和样本数据都指向同一个原则：**数据不干净，回测和风控就不可信**。

## 6. 研究复盘

- `projects/btc_strategies/eLSA/analyse/`
- `projects/btc_strategies/eLSOI/analyse/`
- `projects/btc_strategies/Capital_Cost_Arbitrage/`
- `projects/btc_strategies/research_charts/`

保留分析脚本、价格/价差计算、研究图表和失败记录，便于回看和复盘。

## 7. 边界与局限

- 这是个人研究项目，不是完整机构级风控系统；
- 没有宣称实盘收益、没有承诺未来收益；
- 杠杆、对冲和限额逻辑只覆盖本仓库涉及的研究场景；
- 实际使用应先在模拟盘/测试环境验证，并遵守交易所与券商规则；
- 本项目不构成投资建议。
