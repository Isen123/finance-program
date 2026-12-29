# 因子阈值只能用昨天以前的数据

写 eLSA / eLSOI 那套日线规则的时候（代码在 `strategies/crypto/signals/eLSA/eLSA4_an1_v1.py`），最容易犯的错是把当天的数据算进阈值里。回测时看着很美，实盘一上就发现"昨天收盘才能算出来的数，昨天开盘就用上了"。

M3 规则是这样写的：

```python
df0["vol"] = np.log(df0["close"] / df0["close"].shift(1)).shift(1).rolling(Wv).std()
df0["accel2"] = df0["eLSAR"] - df0["eLSOIR"]                    # eLSA 增速 − eLSOI 增速
df0["accel2_x_vol"] = df0["accel2"] * df0["vol"]                # 增速差 × 波动
df0["rk_eLSAR"] = df0["eLSAR"].rolling(Wr).rank(pct=True)       # 当日 eLSAR 在过去 Wr 日的百分位
df0["accel2_x_vol_q"] = df0["accel2_x_vol"].rolling(Wq).quantile(q).shift(1)
df0["rk_eLSAR_q"] = df0["rk_eLSAR"].rolling(Wq).quantile(q).shift(1)
df0 = df0[df0["accel2_x_vol"] >= df0["accel2_x_vol_q"]]
df0 = df0[df0["rk_eLSAR"] >= df0["rk_eLSAR_q"]]
```

几个要点：

- 阈值是 `rolling(Wq).quantile(q).shift(1)`。滚动的分位数窗口里会包含当天，`shift(1)` 把它挪回"截至昨天"的窗口，今天开盘前能拿到的就是昨天收盘后算出来的那个数。
- 波动 `vol` 先 `close / close.shift(1)` 算昨天的涨跌，再 `.shift(1)` 之后才 `rolling(Wv).std()`，当天收盘价不参与。
- eLSA、eLSOI 这类指标本身用当天的值没有问题（交易所当天就公布）；但用价格、成交量滚出来的东西，一律要先 `shift(1)` 再用。
- N1 规则同理：`z_LSA`、`LSA_eLSA` 两个条件都是和 `rolling(Wq).quantile(q).shift(1)` 比较，不能跟当天的分位比。

自己检查有没有混进当天的数据，我的办法是：把阈值那一列改成"只用 <= 昨天 的数据重新算一遍"，和原代码的结果对比，一致才放心。对不上就说明窗口里混了当天的数据。

还有一点：`q`、`Wq` 这些参数是扫多档看的，不是挑一个好看的就定下来。扫了 k 档参数，等于做了 k 次比较，阈值定得太贴往往会过拟合，多留一点余量比刚好卡在分位线上稳。
