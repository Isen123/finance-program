# -*- coding: utf-8 -*-
"""
按 OKX 杠杆档位样本，算某个权益下最多能开多少张合约。

逻辑照 execution/okx/lever_data/Max_lever_calculate.py 的 real_max() / max_result()
改成了单腿、不依赖 OKX SDK 的版本。数据读 data/samples/lever_data/real/<合约名>。

用法：
    python examples/max_position_demo.py
    python examples/max_position_demo.py --contract ETH-USDT-SWAP --equity 5000 --price 25
    python examples/max_position_demo.py --plot

只依赖标准库；--plot 时才用 matplotlib 存一张图到 examples/lever_tiers.png。
"""
import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples" / "lever_data" / "real"


def load_tiers(contract):
    """读一个合约的档位表，按 tier 从小到大排。"""
    with (SAMPLES / contract).open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["tier"]))
    return rows


def capacity(row, equity, price):
    """该档杠杆下按权益能开的张数，和该档的 maxAmount 上限取小的。"""
    leverage = float(row["maxLeverage"])
    by_equity = int(leverage * equity / price)
    return min(by_equity, int(float(row["maxAmount"])))


def max_position(tiers, equity, price):
    """逐档往上试，能开的张数不再变多就停在上一档。返回 (档位行, 张数)。"""
    best = tiers[0]
    best_size = capacity(best, equity, price)
    for row in tiers[1:]:
        size = capacity(row, equity, price)
        if size > best_size:
            best, best_size = row, size
        else:
            break
    return best, best_size


def main():
    ap = argparse.ArgumentParser(description="按杠杆档位算最多能开多少张")
    ap.add_argument("--contract", default="BTC-USDT-SWAP", help="data/samples/lever_data/real 下的文件名")
    ap.add_argument("--equity", type=float, default=5000.0, help="账户权益，USDT")
    ap.add_argument("--price", type=float, default=600.0,
                    help="每张合约的价值，USDT。比如 BTC 60000、一张 0.01 BTC，就是 600")
    ap.add_argument("--plot", action="store_true", help="同时画一张图存到 examples/lever_tiers.png")
    args = ap.parse_args()

    tiers = load_tiers(args.contract)
    print("{}  权益={:.0f} USDT  每张合约价值={:.2f} USDT".format(args.contract, args.equity, args.price))
    print("{:>4} {:>10} {:>10} {:>10} {:>10}".format("档位", "最大杠杆", "该档上限", "按权益算", "本档可开"))
    for row in tiers:
        lev = float(row["maxLeverage"])
        by_equity = int(lev * args.equity / args.price)
        limit = int(float(row["maxAmount"]))
        print("{:>4} {:>10.2f} {:>10} {:>10} {:>10}".format(
            int(row["tier"]), lev, limit, by_equity, min(by_equity, limit)))

    best, size = max_position(tiers, args.equity, args.price)
    print()
    print("命中档位 {}：最大杠杆 {:.2f}x，最多开 {} 张".format(best["tier"], float(best["maxLeverage"]), size))

    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        xs = [int(r["tier"]) for r in tiers]
        levs = [float(r["maxLeverage"]) for r in tiers]
        sizes = [capacity(r, args.equity, args.price) for r in tiers]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
        ax1.step(xs, levs, where="mid", color="tab:blue")
        ax1.set_ylabel("max leverage (x)")
        ax1.grid(alpha=0.3)
        ax2.bar(xs, sizes, color="tab:gray")
        ax2.bar([int(best["tier"])], [size], color="tab:red")
        ax2.set_xlabel("tier")
        ax2.set_ylabel("contracts at tier")
        ax2.grid(alpha=0.3, axis="y")
        fig.suptitle("{}  equity={:.0f} USDT  contract value={:.0f} USDT".format(
            args.contract, args.equity, args.price))
        fig.tight_layout()
        out = ROOT / "examples" / "lever_tiers.png"
        fig.savefig(out, dpi=130)
        print("图已存到", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
