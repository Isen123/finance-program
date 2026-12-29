import pandas as pd
from tigeropen.common.consts import Language
from tigeropen.common.util.contract_utils import option_contract
from tigeropen.common.util.order_utils import order_leg, limit_order_with_legs
from tigeropen.common.util.signature_utils import read_private_key
from tigeropen.tiger_open_config import TigerOpenClientConfig
from tigeropen.trade.trade_client import TradeClient

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def option_limit_order(account, stock_objects, end_day, direction,
                       strike_price, action, number, limit_price, stop_price):
    """期权的限价止盈下单"""
    # 初始化
    client_config = TigerOpenClientConfig(sandbox_debug=False)
    client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\secret\tiger_private_key.txt')
    client_config.tiger_id = '20150599'
    client_config.account = '{}'.format(account)  # 20200114180859493,446812
    client_config.language = Language.en_US

    # 2.构建合约对象
    standard_strike_price = str(int(strike_price * 1000)).rjust(8, '0')
    option_objects = '{} {}{}{}'.format(stock_objects, end_day, direction, standard_strike_price)
    contract = option_contract(identifier='{}'.format(option_objects))  # 如：AAPL 210226P00120000

    # 3.创建订单
    # stop_loss_order_leg = order_leg('LOSS', 0.1, time_in_force='DAY')  # 附加止损
    profit_taker_order_leg = order_leg('PROFIT', stop_price, time_in_force='DAY')  # 附加止盈
    order = limit_order_with_legs(account=client_config.account,  # account: 下单账户， 可以使用标准账户、环球账户或模拟账户
                                  contract=contract,  # contract: 要交易的合约对象
                                  action='{}'.format(action),  # action: 交易方向， 'BUY' / 'SELL'
                                  quantity='{}'.format(number),  # quantity: 下单数量
                                  limit_price='{}'.format(limit_price),
                                  order_legs=[profit_taker_order_leg])
    # print(order)
    trade_client = TradeClient(client_config)
    trade_client.place_order(order)


def get_orders(account):
    # 初始化
    client_config = TigerOpenClientConfig(sandbox_debug=False)
    client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\secret\tiger_private_key.txt')
    client_config.tiger_id = '20150599'
    client_config.account = '{}'.format(account)  # 20200114180859493,446812
    client_config.language = Language.en_US
    trade_client = TradeClient(client_config)
    orders = trade_client.get_open_orders(account=account)
    # order_num = len(orders)
    # print(order_num)
    # print(orders)
    orders_list = []
    for order in orders:
        order = str(order)
        order = order.split('(', maxsplit=1)[-1]
        order = order.rstrip(')}')
        contract_seg = order.split(',')[34]
        del_seg = order.split(',')[34] + ','
        # print(contract_seg)
        order = order.replace(del_seg, '')
        stock = contract_seg[12:19]
        stock = stock.replace(' ', '')
        order = "{}, '{}':'{}'".format(order, 'name', stock) + '}'
        # print(order)
        order = eval(order)
        orders_list.append(order)
    df = pd.DataFrame(orders_list)
    # print(df)
    monitor_list = []
    for index, row in df.iterrows():
        if row['action'] == 'BUY':
            monitor_list.append(row['name'])
        else:
            df = df.drop([index], axis=0)

    monitor_list = list(set(monitor_list))
    # print(df)
    # print(monitor_list)
    return df, monitor_list


def cancel_orders(account, cancelId):
    # 初始化
    client_config = TigerOpenClientConfig(sandbox_debug=False)
    client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\secret\tiger_private_key.txt')
    client_config.tiger_id = '20150599'
    client_config.account = '{}'.format(account)  # 20200114180859493,446812
    client_config.language = Language.en_US
    trade_client = TradeClient(client_config)
    trade_client.cancel_order(account=account, id=cancelId)


if __name__ == '__main__':
    the_account = 20200114180859493
    the_stock_objects = 'META'
    the_end_day = 230224
    the_direction = 'C'
    the_strike_price = 170.0
    the_action = 'BUY'
    the_number = 2
    the_limit_price = 0.1
    the_stop_price = 1.2
    option_limit_order(the_account, the_stock_objects, the_end_day, the_direction,
                       the_strike_price, the_action, the_number, the_limit_price, the_stop_price)
    # while True:
    df, monitor_list = get_orders(the_account)
    print(df, monitor_list)
    # cancel_orders(the_account, 29909457382147072)
