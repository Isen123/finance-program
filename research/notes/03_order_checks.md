# 套利下单前的几个检查

期现套利（`strategies/crypto/arbitrage/future_swap_arbitrage/`）两条腿下单之前，会先过几个数，代码分别在 `execution/okx/` 和策略目录里。

## 1. 交易所给的最大可交易量

`execution/okx/Account_message.py` 里调的 OKX `get_maximum_trade_size`，空腿、多腿各查一次：

```python
short_max_open = accountAPI.get_maximum_trade_size(short_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
long_max_open = accountAPI.get_maximum_trade_size(long_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
return [short_max_open['maxBuy'], long_max_open['maxBuy']]
```

返回值是交易所按当前保证金、杠杆、盘口算出来的最大可买张数，不是我想开多少就开多少。

## 2. 按杠杆档位算的可开张数

`execution/okx/lever_data/Max_lever_calculate.py` 的 `max_result()` 从第 0 档杠杆开始，一档一档往上试：

```python
maxLeverage = int(float(df_short.iloc[lever_grade]['maxLeverage']))
short_limit_max = int(df_short.iloc[lever_grade]['maxAmount'])       # 该档最多张数
short_caculate_max = int(maxLeverage * usdt_result / price)          # 按权益能开多少
short_real_max = min(short_caculate_max, short_limit_max)
```

一档一档加，加到某一档 `min(计算张数, 该档上限)` 不再变大，就退回上一档，返回 `(张数, 杠杆)`。杠杆越高，单档能开的张数上限反而越小，所以不是杠杆拉满就最划算。

档位数据在 `Lever_list_operate.py` 里读：先找本地 `lever_data/real|simulate/<合约名>`，没有就调 OKX 的 tier 接口拉一份存下来。`flag='2'` 读 simulate 目录，`flag='0'` 读 real 目录。样本格式见 `data/samples/lever_data/`。

## 3. 本地持仓记录

`Hedge_order_operate.py` 用 `read_position()` / `write_position()` 把两条腿的持仓记在一个本地 csv 里，路径是 `situation/<short>==<long>`。`FS_signal.py` 里的 `get_position()` 读这个数：0 就认为没仓，正负号区分是哪个方向的仓。下单后 `write_position()` 把 delta 加进去。

这份记录是自己写的，交易所那边的真实持仓要靠 `Order.py` / 账户接口另外对。

## 4. 模拟盘还是实盘

消息列表最后一位是 flag：`'2'` 模拟盘，`'0'` 实盘。`FS_implement.py` 顶部两行都写着：

```python
simulate_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '2']
real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
```

`Hedge_order_operate.py` 的 `shrink_in` / `expand_in` / `out` 第一件事就是 `adjust_lever()` 把杠杆设成配置里的值，再 `place_order`。跑之前确认传进去的是哪一条 message。

## 5. 价差用盘口价算

`FS_signal.py` 的 `premium_rate()` 取的是两个合约 ticker 里的 `askPx` / `bidPx`（买一卖一），不是最新成交价：

```python
shrink_premium_rate = (long_sell[0] - short_buy[0]) / short_buy[0]   # 做多 long、做空 short
```

价差要能覆盖手续费和滑点才开仓，`FS_implement.py` 里每对合约后面的 `shrink_in_rate`、`expand_in_rate`、`shrink_out_rate`、`expand_out_rate` 四个阈值就是干这个用的。
