# 示例

不用连交易所、不用装 SDK，读仓库里的样本数据就能跑。

## max_position_demo.py

按 OKX 的杠杆档位表，算某个权益下最多能开多少张合约。算法照 `execution/okx/lever_data/Max_lever_calculate.py` 的 `real_max()` / `max_result()` 改成了单腿版本，读的是 `data/samples/lever_data/real/<合约名>`。

```bash
python examples/max_position_demo.py
python examples/max_position_demo.py --contract ETH-USDT-SWAP --equity 5000 --price 25
python examples/max_position_demo.py --plot     # 顺便存图到 examples/lever_tiers.png
```

默认参数（BTC-USDT-SWAP，权益 5000 USDT，每张合约 600 USDT）的输出：

```text
  档位       最大杠杆       该档上限       按权益算       本档可开
   1     125.00        500       1041        500
   2     100.00       3000        833        833
   3      66.66      12000        555        555
   4      50.00      22000        416        416
   ...
  20      10.00     182000         83         83

命中档位 2：最大杠杆 100.00x，最多开 833 张
```

每一档能开的张数是 `min(最大杠杆 × 权益 ÷ 每张合约价值, 该档 maxAmount)`。第 1 档杠杆最高（125x），但被该档 500 张的上限卡住；第 2 档杠杆降到 100x，上限放开了，能开 833 张；再往上杠杆更低，能开的张数反而变少。

`--plot` 存的图：

![杠杆档位示例](lever_tiers.png)

## leverage_tiers.ipynb

同一个例子的 notebook 版：读档位表、对比 1000 / 5000 / 20000 三档权益、画图。已经执行过，输出在文件里。
