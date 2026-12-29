# BTC Strategies

BTC 多策略套利研究：从数据采集、信号、订单执行、对冲到收益分析。

## Modules

| Module | Focus |
|---|---|
| `basic_tool/` | 账户、订单、合约查询、最大可交易数量 |
| `candlestick_shadow/` | K 线影线分析 |
| `Capital_Cost_Arbitrage/` | 资金成本/资金费率套利 |
| `eLSA/` | 价差/统计策略分析与实现 |
| `eLSOI/` | 价差/统计策略分析与实现 |
| `future_future_Arbitrage/` | 期期套利 |
| `future_swap_Arbitrage/` | 期现/永续套利、对冲、杠杆数据 |
| `short_long_regression/` | 多空回归策略 |
| `short_new_coin/` | 新币做空策略 |
| `web3_strategy/` | Web3 策略研究 |
| `research_charts/` | 早期研究图表 |

## Risk-aware parts

- `basic_tool/Account_message.py`：交易前查询多/空最大可交易数量；
- `future_swap_Arbitrage/lever_data/Max_lever_calculate.py`：杠杆计算；
- `future_swap_Arbitrage/lever_data/Lever_list_operate.py`：杠杆配置管理；
- `future_swap_Arbitrage/Hedge_order_operate.py`：对冲订单；
- `future_future_Arbitrage/FFA_order.py`、`future_swap_Arbitrage/FS_implement.py`：订单与实现；
- `example/example_real.py`：模拟/实盘环境隔离示例。

## Notes

- 代码中不保存真实 API Key；请使用根目录 `.env.example`。
- 部分脚本依赖 OKX SDK、历史数据目录或本地配置，运行前请按实际路径调整。
- 研究图表和杠杆数据样例分别位于 `research_charts/` 与根目录 `data_samples/lever_data/`。
- 仅用于研究/学习，不构成投资建议。
