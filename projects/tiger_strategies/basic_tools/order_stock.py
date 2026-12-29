from tigeropen.common.consts import Language
from tigeropen.common.util.contract_utils import stock_contract
from tigeropen.common.util.order_utils import market_order
from tigeropen.common.util.signature_utils import read_private_key
from tigeropen.tiger_open_config import TigerOpenClientConfig
from tigeropen.trade.trade_client import TradeClient
from invite_basic_api.account_information import account_information_stock
import pandas as pd


def basic_order(account, action, number):
    # 2.初始化
    def get_client_config():
        client_config = TigerOpenClientConfig(sandbox_debug=False)
        client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\private_key.txt')
        client_config.tiger_id = '20150599'
        client_config.account = '{}'.format(account)  # 20200114180859493,446812
        client_config.language = Language.en_US
        return client_config

    client_config = get_client_config()
    trade_client = TradeClient(client_config)

    # 2.构建合约对象
    contract = stock_contract(symbol='UPRO', currency='USD')

    # 3.创建订单
    order = market_order(account=client_config.account,  # account: 下单账户， 可以使用标准账户、环球账户或模拟账户
                         contract=contract,  # contract: 要交易的合约对象
                         action='{}'.format(action),  # action: 交易方向， 'BUY' / 'SELL'
                         quantity='{}'.format(number))  # quantity: 下单数量
    trade_client.place_order(order)


class Order:
    def __init__(self, account, price, position):
        self.account = account
        self.price = price
        self.position = position

    def up_in(self):
        fund = account_information_stock(self.account)['cash']
        order_num = int(fund * 1.9 / self.price)
        basic_order(account=self.account, action='BUY', number=order_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('up in, time:{}, fund:{}, all order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund),  order_num))
        return order_num

    def down_in(self):
        fund = account_information_stock(self.account)['cash']
        order_num = int(fund * 1.6 / self.price)
        basic_order(account=self.account, action='SELL', number=order_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('down in, time:{}, fund:{}, all order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund),  order_num))
        return order_num

    def up_to_down(self):
        fund = account_information_stock(self.account)['cash']
        out_num = int(self.position)
        sell_num = int(fund * 1.6 / self.price)
        order_num = out_num + sell_num
        basic_order(account=self.account, action='SELL', number=out_num)
        basic_order(account=self.account, action='SELL', number=sell_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('up to down, time:{}, fund:{}, last pos:{}, all order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund),  self.position, order_num))
        return sell_num

    def down_to_up(self):
        fund = account_information_stock(self.account)['cash']
        out_num = int(self.position)
        buy_num = int(fund * 1.9 / self.price)
        order_num = out_num + buy_num
        basic_order(account=self.account, action='BUY', number=out_num)
        basic_order(account=self.account, action='BUY', number=buy_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('down to up, time:{}, fund:{}, last pos:{}, all order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund),  self.position, order_num))
        return buy_num

    def close_up(self):
        order_num = int(self.position)
        basic_order(account=self.account, action='SELL', number=order_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('Close up, time:{}, all order number:{}\n\n\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  order_num))

    def close_down(self):
        order_num = int(self.position)
        basic_order(account=self.account, action='BUY', number=order_num)
        with open(r'C:\Users\17720\Desktop\Python\Tiger\API\record.txt', 'a') as f:
            f.write('Close down, time:{}, all order number:{}\n\n\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),  order_num))
