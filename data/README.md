# 数据

## collectors/

数据采集脚本，按市场分两个目录。

### crypto/（10 个）

- `save_history_okx.py`、`save_history_bnc.py`：OKX、币安永续合约历史 K 线
- `okx_history_candles.py`：OKX `history-candles` 接口翻页取 K 线的函数版（单次 300 根，`after` 往前翻）
- `save_eLSR_okx.py`、`save_eLSR_bnc.py`：精英多空账户比、持仓比数据
- `资金费爬虫.py`、`资金费爬虫示例.py`：资金费率
- `save_coin_1m_CMC.py`、`save_coin_1m_GMGN.py`：新币 1 分钟 K 线（CMC、GMGN）
- `save_banker_url.py`：抓庄家币的链接（用 DrissionPage 开浏览器）

### stock/（13 个）

- `tiger_stock_1d.py`、`tiger_stock_15m_yearUp_fast.py`、`tiger_stock_1m_monthUp_all.py`、`tiger_stock_1m_weekUp_fast.py` 等：Tiger 接口的股票日线、分钟线，按涨幅榜筛
- `tencent_stock_1d.py`：腾讯行情日线
- `tiger_option_tk_dayUp_fast.py`、`spider_singleOption_list.py`、`spider_singleOption_dayKline.py`、`spider_singleOption_dayTrades.py`：期权合约列表、日线、逐笔
- `spider_singleStock_dayKline.py`：个股日 K
- `tiger快捷日更.py`：每日更新
- `阿里api示例.py`：阿里云行情接口的调用示例

## samples/

`data/samples/lever_data/` 里是 49 个杠杆档位样本：`real/` 28 个，`simulate/` 21 个。文件名是合约名（如 `BTC-USDT-SWAP`、`BTC-USD-FUTURES`），内容是当时 OKX 返回的杠杆档位表，`execution/okx/lever_data/` 的脚本按这个格式读。

每个文件是 CSV，一个合约 20 档左右，字段：

| 字段 | 含义 |
|---|---|
| `tier` | 档位序号，从 1 开始 |
| `maxLeverage` | 这一档允许的最大杠杆 |
| `maxAmount` | 这一档最多能持仓的张数 |
| `minAmount` | 这一档的最小张数 |
| `imr` | 初始保证金率（开仓保证金占名义价值的比例） |
| `mmr` | 维持保证金率（算强平价用） |
| `optionMarginFactor` | 接口返回的其他字段，这个仓库里没用到 |
| `preLiquidRatio` | 同上 |
| `quoteMaxBorrow` | 同上（合约样本的这一列是空的） |

想直接看这些数怎么用，跑一下 `examples/max_position_demo.py`。

### elite_ls_daily/

6 个合约（SUI、XRP、BONK、NEAR、LINK、UNI）的日线样本，2024-02-01 ~ 2026-12-27，每个合约一个 CSV：
`date, open, high, low, close, amount, eLSA, eLSOI`。

就是把 `swap/all_swap/1d` 的 K 线、`eliteLSAccountRatio/1d` 的 eLSA、`eliteLSOIRatio/1d` 的 eLSOI 按日期并到一张表里，给 `case_studies/elite_long_short_ratio/backtest_elsa2.py` 当跑通用的最小输入用（这个脚本默认读它）。完整数据有 288 个合约，不在仓库里。

## 说明

- 数据都来自公开行情接口：交易所 API、券商接口、新浪 / 腾讯 / 东方财富 / CMC / GMGN 的网页接口。
- 完整数据（K 线、tick、资金费率等）有 20GB 以上，放在本机，没有上传。仓库里只有格式样本。
- 不含账户信息、交易记录和个人信息。
