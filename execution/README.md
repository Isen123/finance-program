# 交易接口与风控

账户、下单、杠杆档位、WebSocket 这些交易链路的东西原来散在几个策略目录里（`btc_strategies/basic_tool`、`example`、`future_swap_Arbitrage/lever_data`、`futu_strategies/basic_tools`、`tiger_strategies/basic_tools`），现在按平台归到 `okx/`、`futu/`、`tiger/` 下面。

## okx/

| 文件 | 做什么 |
|---|---|
| `Account_message.py` | `account_message()` 调 `get_maximum_trade_size`，分别查空腿、多腿最多能开多少张 |
| `Order.py` | 限价单等下单封装；`simulate_message` / `real_message` 对应模拟盘和实盘 |
| `spider_contract.py` | 拉 OKX 合约列表，处理当周/次周/当季/次季合约的切换 |
| `Spider_contract_旧版.py` | 旧版合约列表脚本 |
| `example_real.py` | OKX 各 API 的调用示例 |
| `websocket_example_real.py` | WebSocket 登录、订阅、下单的示例 |
| `lever_data/Lever_list_operate.py` | 读杠杆档位：先找本地 `lever_data/real|simulate/<合约名>`，没有就调 OKX 的 tier 接口拉一份存盘 |
| `lever_data/Max_lever_calculate.py` | `max_result()` 逐档试杠杆，算最多能开多少张 |

### 下单前的三个数

写套利脚本的时候，下单前会先过这三个东西，代码分别在下面几处。

**1. 交易所给的最大可交易量**

`Account_message.py`（`FS_signal.py` 里也有一份一样的 `get_max_num()`）：

```python
short_max_open = accountAPI.get_maximum_trade_size(short_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
long_max_open = accountAPI.get_maximum_trade_size(long_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
return [short_max_open['maxBuy'], long_max_open['maxBuy']]
```

**2. 按杠杆档位算出来的可开张数**

`lever_data/Max_lever_calculate.py` 的 `max_result()` 从第 0 档开始，一档一档往上试：

```python
short_caculate_max = int(maxLeverage * usdt_result / price)
short_real_max = min(short_caculate_max, short_limit_max)   # 和该档的 maxAmount 取小的
```

加到某一档，能开的张数不再变大，就退回上一档，返回 `(最大张数, 杠杆)`。档位数据里的 `maxLeverage`、`maxAmount` 是从 OKX 的 tier 接口拿的，样本的格式在 `data/samples/lever_data/` 里能看到；这段逻辑有个不依赖 SDK 的单腿版本，在 `examples/max_position_demo.py`。

**3. 本地持仓记录**

`future_swap_arbitrage/Hedge_order_operate.py` 用 `read_position()` / `write_position()` 把两条腿的持仓写到一个本地 csv（`situation/<short>==<long>`），`FS_signal.py` 的 `get_position()` 判断要不要开仓、平仓前会先读它。

### 模拟盘和实盘

消息列表的最后一个元素是 flag：`'0'` 实盘，`'2'` 模拟盘（OKX SDK 的写法）。每个脚本顶部基本都有这两行：

```python
simulate_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '2']
real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
```

跑之前先确认调用的是哪一个。WebSocket 示例只做行情登录和订阅。

## futu/

- `account_information.py`：账户、持仓、订单查询
- `order_option.py`：期权下单、撤单

## tiger/

- `account_information.py`：账户信息、持仓、订单
- `order_option.py` / `order_future.py` / `order_stock.py`：期权、期货、股票下单
- `get_all_contrct.py`：合约列表
- `test_order.py`：测试下单

## 已知问题

- 没有单元测试，接口字段是按当时 OKX v5、Futu、Tiger 的 SDK 写的。
- 不少文件里是写死的本机路径和旧 import 名，根目录 README 里有说明。
- 实盘/模拟盘只靠一个 flag 区分，没有硬隔离，用的时候自己小心。
