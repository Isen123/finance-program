# 研究记录

## charts/

41 张早期研究图表，当时用 matplotlib 画的，看的是不同合约组合、不同周期下的价差和溢价率。

- `week_03/`、`week_04/`、`week_05/`：按研究周次分，下面按 K 线周期分（`60min`、`360min`、`1440min` 等）
- `spy_qqq/`：SPY 和 QQQ 的对比图（日、周、月）

文件名里 `A==B` 是两个合约的价差/比价，比如 `BTC-USDT-SWAP==BTC-USDT-211022.jpg`。这些图只是当时的研究记录，不代表现在还能复现。

拿一张当样子（`week_03/360min/BTC-USDT-SWAP==BTC-USDT-211015.jpg`，上面是价差，下面是两个合约的价格）：

![BTC-USDT-SWAP 与 BTC-USDT-211015 价差](charts/week_03/360min/BTC-USDT-SWAP==BTC-USDT-211015.jpg)

## notes/

三篇复盘：

- [01_threshold_shift.md](notes/01_threshold_shift.md)：因子阈值为什么只能用昨天以前的数据
- [02_new_coin_short.md](notes/02_new_coin_short.md)：新币做空里上市首日的坑
- [03_order_checks.md](notes/03_order_checks.md)：套利下单前的几个检查
