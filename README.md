# finance-program

我是 Isen，在成都做 Python 量化研究，求职方向是风控 / 数据分析。这个仓库放的是我 2023 年到现在写的一些代码，主要有三块：

- OKX 上永续、交割合约的套利策略和因子策略
- Futu、Tiger 接口上的美股股票、期权、期货策略
- 数据采集、下单执行、杠杆计算这些配套脚本

仓库里一半是回测分析脚本，一半是接模拟盘/实盘接口的交易脚本。API 密钥全部从环境变量读，见 `.env.example`，仓库里没有真实账号信息。

## 目录

```text
strategies/     策略
  crypto/       OKX 永续、交割合约
    arbitrage/  期现套利、期期套利、资金成本套利
    signals/    eLSA / eLSOI 因子、K 线影线、多空回归、新币做空、链上跟庄
  stocks/       美股股票策略（Futu、Tiger）和 A 股因子筛选（大智慧）
  options/      美股期权策略（Futu、Tiger）
  futures/      Tiger 期货策略
execution/      交易接口与风控：OKX / Futu / Tiger 的账户、下单、杠杆、WebSocket
data/           采集脚本 + 杠杆档位样本
research/       研究图表和几篇笔记
case_studies/   两个写得细一点的案例
examples/       不用装 SDK、直接读样本就能跑的小例子
tests/          仓库自检：语法编译、密钥扫描、README 链接
```

各目录的说明：

- [strategies/README.md](strategies/README.md)：每个策略是做什么的、主要文件
- [execution/README.md](execution/README.md)：交易接口，以及下单前的几个检查（最大可交易量、杠杆档位、持仓记录、模拟/实盘）
- [data/README.md](data/README.md)：采集脚本和数据样本
- [research/README.md](research/README.md)：图表和笔记索引
- [case_studies/crypto_arbitrage/README.md](case_studies/crypto_arbitrage/README.md)：期现套利从信号到下单一整套（代码结构，没有回测结果）
- [case_studies/elite_long_short_ratio/README.md](case_studies/elite_long_short_ratio/README.md)：eLSA / eLSOI 因子的规则，和一次可复现的回测（2025–2026 年化 15.4%、最大回撤 3.9%；逐笔明细在 `trades.csv`）
- [examples/README.md](examples/README.md)：能直接跑的示例

## 有多少代码

- 策略脚本 136 个：OKX 合约 52 个，美股期权 43 个，美股股票和 A 股因子 22 个，期货 19 个
- 交易接口 15 个，数据采集 23 个
- 研究图表 41 张；数据样本：杠杆档位 49 个（`data/samples/lever_data/`）、eLSA 日线 6 个合约（`data/samples/elite_ls_daily/`）
- 完整的行情数据 20GB 以上，在本机，没有上传

## 先跑一个能出结果的

```bash
python examples/max_position_demo.py --contract BTC-USDT-SWAP --equity 5000 --price 600
```

读 `data/samples/lever_data/` 里的档位样本，按 `execution/okx/lever_data/Max_lever_calculate.py` 的思路，算这个权益下最多能开多少张。不用装 SDK，不连交易所。跑出来是这样：

![杠杆档位示例](examples/lever_tiers.png)

说明在 [examples/README.md](examples/README.md)，notebook 版在 `examples/leverage_tiers.ipynb`。

另一个能跑出曲线的：`python case_studies/elite_long_short_ratio/backtest_elsa2.py`（默认跑自带的 6 个合约小样本；用全量数据要指定本地的 `AAA_database` 目录，结果见那个目录的 README）。

## 和风控 / 数据分析的关系

仓库里跟这两类岗位最沾边的几块：

- `data/collectors/`：行情、合约、资金费、持仓比数据的采集，字段清洗和对齐
- `execution/README.md`：下单前查最大可交易数量、按杠杆档位算可开张数、持仓记录、模拟/实盘隔离
- `case_studies/elite_long_short_ratio/backtest_elsa2.py`：一条规则从信号到日度权益、回撤的完整回测

## 怎么跑

```bash
cp .env.example .env      # 填自己的 API key
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

`tests/` 只检查语法、有没有疑似写死的密钥、README 里的相对链接，不会连交易所或券商。

跑具体脚本之前，先看几条：

- 很多脚本里写的是我本机的绝对路径（`C:\Users\17720\...`、`D:\python\...`），要改成自己的数据目录。
- 目录重新整理过，有些 `import` 还是旧目录名，比如 `from Hedge_Arbitrage.xxx import ...`，没有逐个改。
- 交易所/券商的 SDK 要单独装：代码里 import 的是 `okex` / `okx`、`futu`、`tigeropen`；部分爬虫还用到 `DrissionPage`、`scrapy`，都没写进 requirements。
- 策略参数里有不少是当时手写的，比如 `BTC-USDT-210409` 这种已经到期的合约，只能当结构参考。
- 下单脚本用 flag 区分环境：`'0'` 是实盘，`'2'` 是模拟盘。

## 说明

- 代码用 MIT 协议，见 `LICENSE`。
- 仓库只保留少量样本数据和早期图表，没有真实账户、密钥和交易记录。
- 图表和回测都是历史数据的结果，不代表实盘收益，不构成投资建议。
