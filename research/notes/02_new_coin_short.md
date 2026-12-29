# 新币做空里上市首日的坑

新币做空（`strategies/crypto/signals/short_new_coin/`）最初的规则写在 `SNC1_an1_v1.py` 的头部：

> 规则：去除首日，首跌后做空，10 个交易日内有效

## 为什么去掉首日

新币上市第一天的 K 线不可信：开盘价是集合竞价/流动性很差的时候打出来的，插针能上下几十个点，缓冲期一过价格经常直接腰斩。把首日算进回测，等于白捡一段根本买不到的收益。

代码里是这么处理的：

```python
df['change'] = df['close'] / df['close'].shift(1)
df.dropna(inplace=True)      # 第一行算不出 change，被丢掉
```

`shift(1)` 之后第一行是 NaN，`dropna` 顺手就把首日去掉了。这一步如果不做，后面所有"首跌"的判断都会被首日的假涨跌带偏。

## 怎么算"首跌"

```python
df['get'] = 2 - df['change']          # 做空的当日收益，跌 5% => 1.05
for index, row in df.iterrows():
    if row['get'] > 1.00:             # 当天收跌
        goal_index = int(index) + 1   # 下一根 K 线做空
        break
    elif index > 10:                  # 10 个交易日内没等到，放弃
        goal_index = -1
        break
```

也就是上市（去掉首日）之后，10 个交易日内出现的第一个下跌日，在它的下一根 K 线开空。

## 收益、杠杆和爆仓

```python
lever_MDD = (1 - goal_message['high'] / goal_message['open']) * lever
if lever_MDD < -1:
    lever_get = 0                     # 盘中先打爆，这一笔全损
else:
    lever_get = (get - 1) * lever + 1
pos_lever_get = (lever_get - 1) * position + 1
```

- 做空最怕的是盘中的上影线：`1 - high/open` 是当天最大浮亏（不加杠杆），乘上 `lever` 后如果小于 -1，就按爆仓算，收益记 0，而不是记"收盘回本了"。
- 最后乘上仓位 `position` 才是这一笔对总资金的影响。
- 还有一条成交额过滤：信号前一天的成交额 `amount` 低于 7000 万就不做（除非在 `preTrade_list` 白名单里），小币的盘口太薄，滑点能把收益吃光。

## 后面几版

- `SNC2`、`SNC3`、`SNC4` 在 SNC1 上加条件、改持有时间（"未盈利延长持有 1 日"）。
- `SNC5` 是换了个思路："一红则空"。
- `SNC1_sig.py` 负责每天算"今天适合做空 / 适合平仓"的合约列表，`SNC1_imp.py` 拿这个列表去建仓、平仓（用 `okx` 新版 SDK，不是其他文件里的 `okex` 旧包）。
