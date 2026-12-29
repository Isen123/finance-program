# Isen · Python / Data / Quantitative Research

> 数据采集 → 清洗对齐 → 策略信号 → 回测与风控 → 执行接口 → 复盘

我是 Isen。这里是我的量化研究工作台：把近几年写过的策略代码、数据工具、研究图表和工程文档整理在一起。

我关注三件事：**把数据做干净、把策略做可复现、把风险控制写进流程**。代码主要围绕加密货币套利、股票/期权/期货策略、行情数据采集和交易接口；所有密钥与账户信息都已改为环境变量，仓库不保存真实凭据。

## What I work on

- **数据层**：公开行情/合约数据采集、API 调用、清洗对齐、字段标准化
- **策略层**：跨期/永续套利、统计套利、新股做空、期权组合与对冲、趋势/均值回归策略
- **研究层**：信号构建、回测框架、参数对比、样本外验证、失败记录
- **风险层**：最大可交易数量、杠杆约束、对冲订单、模拟/实盘隔离
- **工程层**：Python / Pandas、WebSocket、订单与账户接口、研究文档

## Featured projects

### 1. BTC 多策略套利研究

`projects/btc_strategies/`

- 期期套利、期现/永续套利、资金费率、跨期价差、短空新币等策略
- 从合约数据采集 → 信号 → 下单 → 对冲 → 收益分析的完整链路
- 包含 41 张早期研究图表和 55 个杠杆数据样本
- 入口：`projects/btc_strategies/README.md`

### 2. Futu 股票与期权策略

`projects/futu_strategies/`

- 股票策略：长线、Super Up、波动率对冲等
- 期权策略：Straddle、加权价格、期权对冲
- 入口：`projects/futu_strategies/README.md`

### 3. Tiger 期权 / 期货 / 股票策略

`projects/tiger_strategies/`

- 期权：公司期权、SPY 期权、期权对冲、加权价格
- 期货：CCI、MA、Magic Nine、动量突破、斜率拟合趋势
- 股票：跟盘策略与数据过滤
- 入口：`projects/tiger_strategies/README.md`

### 4. 数据采集与 API 工具

`projects/data_tools/`

- 公开行情、合约、资金费率、股票数据的采集脚本
- OKX API 工具与合约信息查询
- 入口：`projects/data_tools/README.md`

## Risk-aware engineering

风险控制不是单独的口号，而是写在这条交易链路里的约束：

| 环节 | 代码位置 | 作用 |
|---|---|---|
| 交易前限额 | `projects/btc_strategies/basic_tool/Account_message.py` | 查询多/空方向最大可交易数量 |
| 杠杆约束 | `projects/btc_strategies/future_swap_Arbitrage/lever_data/Max_lever_calculate.py` | 计算/维护合约杠杆与可用杠杆 |
| 杠杆参数管理 | `projects/btc_strategies/future_swap_Arbitrage/lever_data/Lever_list_operate.py` | 按标的维护杠杆配置 |
| 对冲执行 | `projects/btc_strategies/future_swap_Arbitrage/Hedge_order_operate.py` | 对冲下单、持仓与订单操作 |
| 订单与账户 | `projects/btc_strategies/basic_tool/Order.py` | 下单、账户查询、订单状态处理 |
| 模拟/实盘隔离 | `projects/btc_strategies/example/example_real.py` | 使用 flag 区分模拟盘/实盘 |
| 凭证安全 | `.env.example` | 所有 API 密钥通过环境变量注入 |
| 数据质量 | `projects/data_tools/spider/` | 采集、字段整理、数据对齐 |

更完整的说明见 [`docs/risk_control.md`](docs/risk_control.md)。

## Repository map

```text
projects/
  btc_strategies/      # BTC 多策略套利、交易接口、研究图表
  futu_strategies/     # Futu 股票/期权策略
  tiger_strategies/    # Tiger 期权/期货/股票策略
  data_tools/          # 数据采集与 API 工具
  stock_tools/         # 股票因子/选股工具
data_samples/          # 研究图表与杠杆数据样例
docs/                  # 架构、风控、项目地图
```

详细项目清单见 [`docs/project_map.md`](docs/project_map.md)。

## Quick start

```bash
cp .env.example .env
# 在 .env 中填入自己的密钥，不要提交 .env
pip install -r requirements.txt
```

不同策略依赖的券商/交易所 SDK 不同（如 `futu-api`、`tigeropen`、OKX SDK），需要按项目单独安装。仓库中的代码是研究/学习用途，默认不连接真实账户。

## Data & privacy

- 仓库不包含真实 API Key、密码、Cookie、账户信息或客户数据；
- `data_samples/` 只保留少量研究图表和杠杆数据样例，不包含完整行情数据库；
- 图表仅用于研究展示，回测/历史结果不代表未来收益；
- 本项目不构成投资建议。

## Tech stack

`Python` · `Pandas` · `NumPy` · `Requests` · `WebSocket` · `Matplotlib` · `OKX / Futu / Tiger APIs`

---

## About (English)

I'm Isen. This repository is my quantitative research workspace: data collection, cleaning, strategy signals, backtesting, risk-aware execution, and reproducible research documentation. All credentials are environment-based; no real keys or account data are stored here.
