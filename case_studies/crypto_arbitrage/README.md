# 期现套利：从信号到下单一整套

代码在 `strategies/crypto/arbitrage/future_swap_arbitrage/`，执行相关的在 `execution/okx/`。

这篇只讲代码结构（信号 → 下单 → 持仓记录 → 杠杆约束）。当时没有留下可复现的回测数据，所以没有像 eLSA 那篇一样的结果图和收益数字。

## 在做什么

同一标的的永续合约和交割合约，价格会拉开。做多相对便宜的一条腿、做空相对贵的一条腿，等价差收回来再平掉。两条腿方向相反，价格涨跌的大部分互相抵消，赚的是价差收敛。

`FS_implement.py` 顶部手写了 9 组标的对：

```python
instid_pair1 = ['BTC-USDT-SWAP', 'BTC-USDT-210409', 0.01, -0.1, 0, 0, 100, 10, 6, 0.01, 100]
```

前两个是 short 腿和 long 腿，后面是进出场阈值和仓位参数（注释里写的顺序：shrink 进场率、expand 进场率、shrink 出场率、expand 出场率、杠杆、USDT 张数、USD 倍率、USDT 合约价值、币本位合约价值）。这些数字是 2021 年调的，合约也早就到期了，只能当结构参考。

## 信号

`FS_signal.py` 里是三段：

**1. 算溢价率**（`premium_rate()`）

取两个合约 ticker 的盘口价（`askPx` / `bidPx`），不是最新成交价：

```python
shrink_premium_rate = (long_sell[0] - short_buy[0]) / short_buy[0]   # 做多 long，做空 short
expand_premium_rate = (long_buy[0] - short_sell[0]) / short_sell[0]  # 做空 long，做多 short
```

**2. 进场信号**（`in_signal()`）

- 先用 `max_result()` 算最大可开张数和杠杆；
- `shrink_rate > shrink_in_rate` → `open shrink`；
- `expand_rate < expand_in_rate` → `open expand`；
- 都不满足 → `waiting for in chance...`。

**3. 出场信号**（`out_signal()`）

- 本地持仓为 0 → `no position`；
- 持仓为负（shrink 仓）且 `expand_rate < shrink_out_rate` → `close shrink`；
- 持仓为正（expand 仓）且 `shrink_rate > expand_out_rate` → `close expand`。

`FS_implement.py` 的 `in_implement()` / `out_implement()` 拿到信号后，用 `while` 循环反复调 `Hedge_order_operate.py` 的 `shrink_in` / `expand_in` / `out`，直到信号不再触发。

## 下单

`Hedge_order_operate.py`：

- `adjust_lever(message, id_pair, lever)`：按配置设两条腿的杠杆；
- `shrink_in` / `expand_in`：按两条腿的计价币（USDT 还是 USD）换算张数和需要换的币，用 `place_order`（现货换币）/ `place_multiple_orders`（两条腿）下单；
- `read_position` / `write_position`：把两条腿的持仓数记在本地 csv（`situation/<short>==<long>`）；
- `out`：读持仓记录，按方向平掉两条腿。

## 下单前的约束

1. **最大可交易量**：`execution/okx/Account_message.py`（`FS_signal.py` 里的 `get_max_num()` 也是同一段）调 `get_maximum_trade_size`，空腿、多腿各查一次。
2. **杠杆档位**：`execution/okx/lever_data/Max_lever_calculate.py` 的 `max_result()` 从第 0 档一档档试，`min(maxLeverage * 权益 / 价格, maxAmount)` 不再变大就退回上一档，返回 `(张数, 杠杆)`。档位数据由 `Lever_list_operate.py` 读本地样本或临时去 OKX 拉。
3. **模拟/实盘**：消息列表最后一位，`'2'` 模拟盘，`'0'` 实盘。

更细的说明见 `research/notes/03_order_checks.md`。

## 这份代码现在的状态

要认的几处问题，直接 clone 是跑不起来的：

- `FS_implement.py` 顶部 import 的还是旧包名 `Hedge_Arbitrage.Ha_signal`、`Hedge_Arbitrage.Hedge_order_operate`；
- `in_signal` 在 `FS_signal.py` 里定义的是 3 个参数（`message, id_pair, lever_list`），`FS_implement.py` 里的调用只传了 2 个；
- `in_signal` 里 `avail_num = 0` 是个占位，还没接上 `get_max_num()`，所以现在总会走到 `open eq is not enough`；
- `instid_pair` 的字段位置几个文件不一致：`FS_implement.py` 的注释写的是 0~1 标的、2~5 四个阈值、6 杠杆、7 张数、8 usd 倍率、9~10 合约价值；`Hedge_order_operate.py` 按这个顺序取（`id_pair[6]` 是 lever）；但 `FS_signal.py` 的 `in_signal()` 把 `id_pair[6]` 当成 number、`id_pair[8]` 当成 usdt_percost、`id_pair[9]` 当成 usd_percost；
- 数据、持仓记录都是写死的本机路径。

## 要用的话

1. 改 import、对齐 `in_signal` 的参数和 `instid_pair` 的字段顺序；
2. `avail_num` 接到 `get_max_num()` / `max_result()` 的返回值上；
3. 换成当前在交易的合约，flag 先设 `'2'` 在模拟盘里跑通，再考虑实盘；
4. 数据路径改成自己的目录。
