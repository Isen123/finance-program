# -*- coding: utf-8 -*-
"""
eLSA2 规则（eLSA 连续 nD 天低于阈值后做空）的日线组合回测。

规则来自 strategies/crypto/signals/eLSA/eLSA2_an1_v1.py，这里改了四处：

1. 时间对齐：原脚本把 K 线（'2025-01-02 00:00:00'）和指标（'2025-01-02'）直接
   merge(on='time')，两种字符串格式对不上，结果一行都匹配不到。这里先统一成日期。
2. eLSOI 过滤只用在入场当天：原脚本会把持仓期里 eLSOI 不达标的交易日从片段里剔掉，
   等于事后挑日子。这里只在信号当天检查一次。
3. 组合权益按日算：原脚本把交易按入场时间排队做 cumprod，重叠的仓位会被重复计算。
   这里每天按持仓逐日盯市：入场日开盘进，eLSA 回升前一天收盘平；每个仓位等权
   w = min(pos, 1/k)（k 是当天同时持仓数），按名义价值扣来回费用。
4. 收益按真实价格算：入场日 open -> close，之后 close -> close。原脚本的"前复权"
   链式处理相当于忽略隔夜跳空，这里不用。

数据目录支持两种结构：
- OKX 原始目录（AAA_database 的 btc_okx）：swap/all_swap/1d、eliteLSAccountRatio/1d、
  eliteLSOIRatio/1d 三个子目录，文件名是合约名；
- 仓库自带的小样本 data/samples/elite_ls_daily：一个合约一个 csv，
  列是 date,open,high,low,close,amount,eLSA,eLSOI。

用法：
    python case_studies/elite_long_short_ratio/backtest_elsa2.py
    python case_studies/elite_long_short_ratio/backtest_elsa2.py \
        --data-root "D:/python/financial engineer/AAA_database/data/btc_okx" \
        --plot case_studies/elite_long_short_ratio/equity_curve.png
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA = REPO_ROOT / "data" / "samples" / "elite_ls_daily"


def is_okx_root(root):
    return (Path(root) / "swap" / "all_swap" / "1d").is_dir()


def list_symbols(root):
    root = Path(root)
    if is_okx_root(root):
        dirs = [
            root / "swap" / "all_swap" / "1d",
            root / "eliteLSAccountRatio" / "1d",
            root / "eliteLSOIRatio" / "1d",
        ]
        names = set()
        for d in dirs:
            names = set(p.name for p in d.iterdir() if p.is_file()) if not names else names & set(
                p.name for p in d.iterdir() if p.is_file())
        return sorted(names)
    return sorted(p.name for p in root.iterdir() if p.is_file() and not p.name.startswith("."))


def load_symbol(root, name):
    root = Path(root)
    if is_okx_root(root):
        k = pd.read_csv(root / "swap" / "all_swap" / "1d" / name,
                        usecols=["open", "high", "low", "close", "amount", "time"])
        e = pd.read_csv(root / "eliteLSAccountRatio" / "1d" / name, usecols=["eLSA", "time"])
        o = pd.read_csv(root / "eliteLSOIRatio" / "1d" / name, usecols=["eLSOI", "time"])
        for df in (k, e, o):
            df["date"] = pd.to_datetime(df["time"]).dt.normalize()
        df = k.merge(e[["date", "eLSA"]], on="date", how="left").merge(o[["date", "eLSOI"]], on="date", how="left")
    else:
        df = pd.read_csv(root / name)
        df["date"] = pd.to_datetime(df["date"]).dt.normalize()
    df = df.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    return df


def consecutive_below(values, threshold):
    """今天为止 eLSA 连续低于阈值的天数。"""
    out = np.zeros(len(values), dtype=int)
    run = 0
    for i, v in enumerate(values):
        run = run + 1 if v < threshold else 0
        out[i] = run
    return out


def find_trades(name, df, nD=3, eLSAS=0.60, eLSOIS=1.15, elsa_elsoi=1.60, amt_lmt=50e6,
                start="2025-01-01", end="2026-12-31"):
    """按 eLSA2 规则找出做空片段。返回每笔的日期序列和做空的日收益。"""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    df = df.reset_index(drop=True)
    lc = consecutive_below(df["eLSA"].astype(float).to_numpy(), eLSAS)
    amount = df["amount"].astype(float).to_numpy()
    n = len(df)
    trades = []
    i = 0
    while i < n:
        if lc[i] == nD and i != n - 1:          # 信号日
            s = i
            j = s + 1
            while j < n and lc[j] != 0:         # 等 eLSA 回到阈值以上
                j += 1
            e = j if j < n else n - 1           # 回升日不持有，和原脚本 df0[s:e] 一致
            part = df.iloc[s:e]
            if not part.empty:
                first = part.iloc[0]
                ok = (first["eLSOI"] < eLSOIS) and (first["eLSA"] + first["eLSOI"] < elsa_elsoi)
                amt = amount[s - 1] if s > 0 else np.nan
                if ok and amt >= amt_lmt and start <= first["date"] <= end:
                    o = part["open"].astype(float).to_numpy()
                    c = part["close"].astype(float).to_numpy()
                    r = np.empty(len(part))
                    r[0] = -(c[0] / o[0] - 1.0)            # 入场日：开盘 -> 收盘
                    r[1:] = -(c[1:] / c[:-1] - 1.0)        # 之后：收盘 -> 收盘
                    trades.append({
                        "name": name,
                        "entry": first["date"],
                        "exit": part["date"].iloc[-1],
                        "hold": len(part),
                        "dates": [pd.Timestamp(d) for d in part["date"]],
                        "r": r,
                    })
            i = j if j > i else i + 1
        else:
            i += 1
    return trades


def simulate(trades, start="2025-01-01", end="2026-12-31", lv=2.0, pos=0.03, fee_rt=0.002):
    """按日权益：w = min(pos, 1/k)，费用 = fee_rt * lv * w（按名义价值来回）。"""
    cal = pd.date_range(start, end, freq="D")
    cal_idx = {d: i for i, d in enumerate(cal)}
    entries, exits, rd = {}, {}, {}
    kept = 0
    for t in trades:
        days = [cal_idx.get(d, -1) for d in t["dates"]]
        if not days or days[0] < 0 or min(days) < 0:
            continue
        rd[kept] = dict(zip(days, t["r"].tolist()))
        entries.setdefault(days[0], []).append(kept)
        exits.setdefault(days[-1], []).append(kept)
        kept += 1

    eq = 1.0
    curve = np.empty(len(cal))
    open_pos = {}
    for d in range(len(cal)):
        ent = entries.get(d, [])
        k = len(open_pos) + len(ent)
        for i in ent:
            w = min(pos, 1.0 / k)
            open_pos[i] = w
            eq *= (1 - fee_rt * lv * w)
        pnl = 0.0
        for i in open_pos:
            r = rd[i].get(d)
            if r is not None:
                pnl += open_pos[i] * lv * r
        eq *= (1 + pnl)
        curve[d] = eq
        for i in exits.get(d, []):
            open_pos.pop(i, None)
    return pd.Series(curve, index=cal), kept


def metrics(curve):
    total = float(curve.iloc[-1])
    ann = total ** (365.25 / len(curve)) - 1
    dd = curve / curve.cummax() - 1
    daily = curve.pct_change().dropna()
    sharpe = float(daily.mean() / daily.std() * np.sqrt(365)) if daily.std() > 0 else float("nan")
    return {"total": total, "ann": ann, "mdd": float(dd.min()), "sharpe": sharpe}


def plot_curve(curve, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    dd = curve / curve.cummax() - 1
    m = metrics(curve)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True,
                                   gridspec_kw={"height_ratios": [2.2, 1]})
    ax1.plot(curve.index, curve.values, color="tab:blue")
    ax1.set_ylabel("equity (start = 1.0)")
    ax1.grid(alpha=0.3)
    ax2.fill_between(dd.index, dd.values * 100, 0, color="tab:red", alpha=0.45)
    ax2.set_ylabel("drawdown (%)")
    ax2.grid(alpha=0.3)
    ax1.set_title("{}   total {:.1%}   annual {:.1f}%   maxDD {:.1f}%".format(
        title, m["total"] - 1, m["ann"] * 100, m["mdd"] * 100))
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description="eLSA2 日线组合回测")
    ap.add_argument("--data-root", default=str(DEFAULT_DATA),
                    help="OKX 原始目录（btc_okx）或仓库样本目录 data/samples/elite_ls_daily")
    ap.add_argument("--start", default="2025-01-01")
    ap.add_argument("--end", default="2026-12-31")
    ap.add_argument("--nD", type=int, default=3)
    ap.add_argument("--eLSAS", type=float, default=0.60)
    ap.add_argument("--eLSOIS", type=float, default=1.15)
    ap.add_argument("--elsa-elsoi", dest="elsa_elsoi", type=float, default=1.60)
    ap.add_argument("--amt-lmt", dest="amt_lmt", type=float, default=50e6)
    ap.add_argument("--lv", type=float, default=2.0)
    ap.add_argument("--pos", type=float, default=0.03)
    ap.add_argument("--fee", type=float, default=0.002, help="按名义价值的来回费用")
    ap.add_argument("--plot", default=None, help="把权益曲线存成 png 的路径")
    ap.add_argument("--trades-csv", default=None, help="把逐笔明细存成 csv 的路径")
    args = ap.parse_args()

    root = Path(args.data_root)
    names = list_symbols(root)
    trades = []
    for name in names:
        try:
            df = load_symbol(root, name)
            trades.extend(find_trades(name, df, args.nD, args.eLSAS, args.eLSOIS,
                                      args.elsa_elsoi, args.amt_lmt, args.start, args.end))
        except Exception as exc:  # 个别合约文件缺列、为空，跳过
            print("skip", name, exc)
    trades.sort(key=lambda t: (t["entry"], t["name"]))
    curve, kept = simulate(trades, args.start, args.end, args.lv, args.pos, args.fee)
    m = metrics(curve)

    print("数据目录: {}".format(root))
    print("合约数: {}，交易笔数: {}".format(len(names), kept))
    print("区间: {} ~ {}".format(args.start, args.end))
    print("总收益: {:+.1%}".format(m["total"] - 1))
    print("年化: {:.1f}%".format(m["ann"] * 100))
    print("最大回撤: {:.1f}%".format(m["mdd"] * 100))
    print("夏普: {:.2f}".format(m["sharpe"]))
    if trades:
        holds = [t["hold"] for t in trades]
        print("平均持仓: {:.1f} 天，最长 {} 天".format(float(np.mean(holds)), max(holds)))
    years = sorted(set(curve.index.year))
    for y in years:
        seg = curve[curve.index.year == y]
        prev = curve[curve.index < seg.index[0]]
        base = prev.iloc[-1] if len(prev) else 1.0
        print("{}: {:+.1%}".format(y, seg.iloc[-1] / base - 1))

    if args.trades_csv:
        rows = [{"name": t["name"], "entry": t["entry"].date(), "exit": t["exit"].date(),
                 "hold": t["hold"], "short_ret": round(float(np.prod(1 + t["r"]) - 1), 4)}
                for t in trades]
        pd.DataFrame(rows).to_csv(args.trades_csv, index=False)
        print("逐笔明细 ->", args.trades_csv)
    if args.plot:
        plot_curve(curve, args.plot, "eLSA2 short, lv={} pos={}".format(args.lv, args.pos))
        print("权益曲线 ->", args.plot)


if __name__ == "__main__":
    main()
