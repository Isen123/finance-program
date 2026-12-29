# eLSA / eLSOI 因子的两条规则

代码在 `strategies/crypto/signals/eLSA/`（6 个文件）和 `strategies/crypto/signals/eLSOI/`（4 个文件），这里以 `eLSA4_an1_v1.py` 为例。

## 数据

OKX 合约持仓数据里三组多空比，按天一条，一个合约一个 csv：

| 列 | 来源目录 | 含义 |
|---|---|---|
| `eLSA` | `eliteLSAccountRatio` | 精英多空账户比 |
| `eLSOI` | `eliteLSOIRatio` | 精英多空持仓比 |
| `LSA` | `LSAccountRatio` | 全市场多空账户比 |

采集脚本在 `data/collectors/crypto/save_eLSR_okx.py`、`save_eLSR_bnc.py`，K 线用 `save_history_okx.py`。

派生列（`analyse_oneSit_oneSwap` 里算的）：

```python
df0['eLSAR'] = df0['eLSA'] / df0['eLSA'].shift()   # eLSA 的增速
df0['eLSOIR'] = df0['eLSOI'] / df0['eLSOI'].shift() # eLSOI 的增速
df0['LSAR'] = df0['LSA'] / df0['LSA'].shift()
df0['changeR'] = df0['close'] / df0['close'].shift(1)
```

## M3 规则

```python
df0["vol"] = np.log(df0["close"] / df0["close"].shift(1)).shift(1).rolling(Wv).std()
df0["accel2"] = df0["eLSAR"] - df0["eLSOIR"]
df0["accel2_x_vol"] = df0["accel2"] * df0["vol"]
df0["rk_eLSAR"] = df0["eLSAR"].rolling(Wr).rank(pct=True)
df0["accel2_x_vol_q"] = df0["accel2_x_vol"].rolling(Wq).quantile(q).shift(1)
df0["rk_eLSAR_q"] = df0["rk_eLSAR"].rolling(Wq).quantile(q).shift(1)
df0 = df0[df0["accel2_x_vol"] >= df0["accel2_x_vol_q"]]
df0 = df0[df0["rk_eLSAR"] >= df0["rk_eLSAR_q"]]
```

两个条件同时满足的 (日期, 合约) 留下来：eLSA 增速减 eLSOI 增速的差，乘上波动，要高于过去 `Wq` 天的 `q` 分位；同时 eLSAR 在过去 `Wr` 天的百分位要高于过去 `Wq` 天的 `q` 分位。

阈值全部 `shift(1)`，用的是昨天收盘为止的信息，原因见 `research/notes/01_threshold_shift.md`。

## N1 规则

```python
df0["z_LSA"] = (df0["LSA"] - df0["LSA"].rolling(Wz).mean()) / df0["LSA"].rolling(Wz).std()
df0["LSA_eLSA"] = df0["LSA"] / df0["eLSA"]
df0["z_LSA_q"] = df0["z_LSA"].rolling(Wq).quantile(q).shift(1)
df0["LSA_eLSA_q"] = df0["LSA_eLSA"].rolling(Wq).quantile(q).shift(1)
df0 = df0[df0["z_LSA"] >= df0["z_LSA_q"]]
df0 = df0[df0["LSA_eLSA"] >= df0["LSA_eLSA_q"]]
```

看的是全市场多空账户比 `LSA` 离自己的均值（过去 `Wz` 天）有几个标准差（z 分数），以及 `LSA / eLSA`（大众和精英谁的账户比更高）。两个都要在前 `Wq` 天的 `q` 分位以上。

## 回测口径

脚本头部写的回测维度：

- `nD`：连续满足的天数；`eLSAS`：做空用的 eLSA 阈值；
- `stpPrR` / `stpLsR`：止盈、止损价（价格倍数，1 是入场价，多头止盈价 = 入场价 × `stpPrR`，止损价 = 入场价 × `stpLsR`，空头反过来用 `2 - x`）；
- `lv` 杠杆、`pos` 仓位、`amtLmt` 最低成交额；
- `mholdN` 最多同时持仓数（`int(1/pos)`）、`mholdT` 最长持有天数。

单笔收益用 `standard_getR_calculate_v2()` 算，参数默认 `mmr=0.004`（维持保证金率）、`fee_rate=0.0005`、`slip=0.0005`（单边），支持资金费率 `funding_rate`。先看盘中最高/最低价有没有先打到止盈或止损，爆仓就记 0，最后再按 `lv`、`pos` 折算到总资金。

## 局限

- 只在日线（bar）上做过；分钟级没测。
- `Wv`、`Wr`、`Wq`、`q`、`Wz` 这些参数是扫多档看的，脚本本身不区分样本内外，同一段区间上扫出来的结果容易过拟合，看的时候要留意。
- 依赖的数据（精英持仓比）只有交易所公布的那一段历史，更早的没有。
