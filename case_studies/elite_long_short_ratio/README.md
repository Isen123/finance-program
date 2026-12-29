# eLSA / eLSOI 因子：规则和一次回测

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

## eLSA4 / eLSA5 里的回测参数

脚本头部写的回测维度：

- `nD`：连续满足的天数；`eLSAS`：做空用的 eLSA 阈值；
- `stpPrR` / `stpLsR`：止盈、止损价（价格倍数，1 是入场价，多头止盈价 = 入场价 × `stpPrR`，止损价 = 入场价 × `stpLsR`，空头反过来用 `2 - x`）；
- `lv` 杠杆、`pos` 仓位、`amtLmt` 最低成交额；
- `mholdN` 最多同时持仓数（`int(1/pos)`）、`mholdT` 最长持有天数。

单笔收益用 `standard_getR_calculate_v2()` 算，参数默认 `mmr=0.004`（维持保证金率）、`fee_rate=0.0005`、`slip=0.0005`（单边），支持资金费率 `funding_rate`。先看盘中最高/最低价有没有先打到止盈或止损，爆仓就记 0，最后再按 `lv`、`pos` 折算到总资金。

## 一次可复现的回测（eLSA2）

`backtest_elsa2.py` 把 eLSA2 那条“eLSA 连续 nD 天低于阈值就做空”的规则，做成了能跑的日线组合回测。

```bash
# 默认跑仓库自带的小样本（6 个合约，用来看脚本能不能跑通）
python case_studies/elite_long_short_ratio/backtest_elsa2.py

# 用本地完整数据（AAA_database 的 btc_okx 目录）
python case_studies/elite_long_short_ratio/backtest_elsa2.py \
    --data-root "D:/python/financial engineer/AAA_database/data/btc_okx" \
    --plot case_studies/elite_long_short_ratio/equity_curve.png
```

### 和原脚本 `eLSA2_an1_v1.py` 的差别

1. 时间对齐：原脚本把 K 线（`2025-01-02 00:00:00`）和指标（`2025-01-02`）直接 `merge(on='time')`，两种字符串格式对不上，合并结果全是空。这里先统一成日期。
2. eLSOI 过滤只用在入场当天：原脚本会把持仓期里 eLSOI / eLSA+eLSOI 不达标的交易日从片段里剔掉，等于事后挑日子；这里只在信号当天检查一次。
3. 组合权益按日算：原脚本把交易按入场时间排队做 `cumprod`，重叠的仓位会重复计算。这里每天盯市：信号当天开盘进，eLSA 回到阈值以上的前一天收盘平（和原脚本 `df0[s:e]` 的切片一致），单仓权重 `w = min(pos, 1/k)`，按名义价值扣来回费用。
4. 收益按真实价格算：入场日 open→close，之后 close→close。原脚本的“前复权”链式处理相当于忽略隔夜跳空，这里不用。

### 参数

| 参数 | 取值 | 含义 |
|---|---|---|
| `nD` | 3 | eLSA 连续低于阈值的天数 |
| `eLSAS` | 0.60 | eLSA 阈值 |
| `eLSOIS` | 1.15 | 入场当天 eLSOI 上限 |
| `elsa_elsoi` | 1.60 | 入场当天 eLSA + eLSOI 上限 |
| `amtLmt` | 5000 万 USDT | 信号前一日的成交额门槛 |
| `lv` / `pos` | 2 / 3% | 杠杆 2 倍，单个仓位 3% 权益 |
| 费用 | 0.2% | 按名义价值来回：手续费 0.05%×2 + 滑点 0.05%×2 |
| 区间 | 2025-01-01 ~ 2026-12-31 | 日线，288 个 OKX 永续合约 |

### 结果（完整数据）

2025-01-01 ~ 2026-12-31，288 个合约，80 笔交易：

| 指标 | 数值 |
|---|---|
| 区间总收益 | +33.1% |
| 年化 | 15.4% |
| 最大回撤 | -3.9% |
| 夏普（日收益年化） | 2.18 |
| 2025 / 2026 | +16.1% / +14.7% |
| 平均持仓 | 5.5 天，最长 58 天 |

![权益曲线](equity_curve.png)

逐笔明细在 [trades.csv](trades.csv)：80 行，每行一笔（合约名、入场日、出场日、持仓天数、做空收益率 `short_ret`）。`short_ret` 是不加杠杆、不算费用、按日收益连乘的原始做空收益。

### 参数敏感性

同样的回测，把参数动一小格（杠杆、仓位不变）：

| 改动 | 笔数 | 年化 | 最大回撤 |
|---|---|---|---|
| 基准 | 80 | 15.4% | -3.9% |
| eLSAS 0.55 | 49 | 5.8% | -5.7% |
| eLSAS 0.65 | 105 | 13.7% | -4.9% |
| eLSOIS 1.10 | 76 | 13.0% | -4.1% |
| elsa_elsoi 1.55 | 71 | 14.7% | -4.3% |
| elsa_elsoi 1.70 | 103 | 9.4% | -8.7% |
| amtLmt 2000 万 | 167 | 15.6% | -7.0% |
| amtLmt 1 亿 | 39 | 4.7% | -4.3% |
| nD 2 | 135 | 18.3% | -5.4% |
| nD 4 | 63 | 4.5% | -7.1% |

这套参数是在同一段数据上扫了一千多组阈值之后挑出来的一个代表点，稍微动一点收益就掉（见上表），有过拟合的成分。它是一段样本内回测，不是实盘，也不代表以后能赚钱。

## 局限

- 只在日线（bar）上做过；分钟级没测。
- `Wv`、`Wr`、`Wq`、`q`、`Wz` 这些参数是扫多档看的，脚本本身不区分样本内外，同一段区间上扫出来的结果容易过拟合，看的时候要留意。
- 依赖的数据（精英持仓比）只有交易所公布的那一段历史，更早的没有。
