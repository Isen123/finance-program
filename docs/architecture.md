# Architecture

## Research pipeline

```mermaid
flowchart LR
    A[公开数据 / 交易所 API / 券商 SDK] --> B[data_tools: 采集与清洗]
    B --> C[数据集 / 指标 / 杠杆数据]
    C --> D[策略信号]
    D --> E[回测 / 风险指标 / 研究图表]
    E --> F[订单 / 对冲 / WebSocket]
    F --> G[仓位与账户]
    G --> H[复盘与文档]
```

## Layers

### 1. Data layer

- `projects/data_tools/spider/`：公开行情、合约、资金费率、股票数据采集；
- `projects/btc_strategies/basic_tool/spider_contract.py`：合约信息采集；
- 输出经过清洗、对齐、字段标准化，再供策略使用。

### 2. Strategy layer

- BTC：期期、期现/永续、资金费率、统计/价差、新币做空；
- Futu：股票趋势、波动率对冲、期权 straddle、加权价格；
- Tiger：期权对冲、期权 CP、期货趋势/突破、股票跟盘。

### 3. Backtest & research layer

- 策略分析脚本、价差/收益计算、研究图表；
- `data_samples/lever_data/`：杠杆数据样例；
- `projects/btc_strategies/research_charts/`：早期研究图表。

### 4. Execution layer

- `basic_tool/Order.py`：账户/订单接口；
- `future_future_Arbitrage/*_order.py`、`future_swap_Arbitrage/Hedge_order_operate.py`：订单与对冲；
- `example/websocket_example_real.py`：WebSocket 登录、订阅、交易接口示例。

### 5. Risk & safety layer

- 交易前最大可交易数量查询；
- 杠杆数据与杠杆上限计算；
- 对冲订单与持仓管理；
- 模拟/实盘 flag 隔离；
- 所有密钥通过环境变量注入，仓库不保存真实凭据。

详细说明见 [`risk_control.md`](risk_control.md)。

## Design principles

1. **数据先行**：先保证数据源、字段、时间对齐，再做策略。
2. **可复现**：保留分析脚本、参数和失败记录，不只保留结论。
3. **风险内建**：限额、杠杆、对冲、环境隔离写在交易链路里。
4. **安全默认**：真实密钥不进入代码；示例只保留占位符。
5. **文档化**：每个模块有独立 README，根 README 只做导航。

## Limitations

- 这是个人研究代码集，不是机构级生产系统；
- 部分脚本依赖第三方 SDK、历史数据或特定目录结构，不能保证开箱即用；
- 回测/历史图表不代表未来收益，不构成投资建议。
