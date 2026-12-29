import pandas as pd
from tigeropen.common.consts import Language
from tigeropen.common.util.contract_utils import future_contract
from tigeropen.common.util.order_utils import market_order
from tigeropen.common.util.signature_utils import read_private_key
from tigeropen.tiger_open_config import TigerOpenClientConfig
from tigeropen.trade.trade_client import TradeClient
from account_information import account_information
import time


def basic_order(account, symbol, action, number, multiplier, endtime, exchange):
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

    # 2.构建期货合约对象
    contract = future_contract(symbol='{}'.format(symbol),  # CN,MES
                               currency='USD',  # 交易货币，使用 currency 对应的值
                               expiry='{}'.format(endtime),  # 到期时间，使用 last_trading_date 对应的值
                               multiplier=int('{}'.format(multiplier)),  # 合约乘数，使用 multiplier 对应的值
                               exchange='{}'.format(exchange))  # SGX,GLOBEX

    # 3.创建订单
    order = market_order(account=client_config.account,  # account: 下单账户， 可以使用标准账户、环球账户或模拟账户
                         contract=contract,  # contract: 要交易的合约对象
                         action='{}'.format(action),  # action: 交易方向， 'BUY' / 'SELL'
                         quantity='{}'.format(number))  # quantity: 下单数量
    trade_client.place_order(order)


class Order:
    def __init__(self, account, price, symbol, multiplier, endtime, exchange, position):
        self.account = account
        self.price = price
        self.symbol = symbol
        self.multiplier = multiplier
        self.endtime = endtime
        self.exchange = exchange
        self.position = position
        self.lever = 0.9

    def up_in(self):
        fund = account_information(self.account)['available_funds']
        order_num = int(fund * self.lever / self.price)
        # print(fund,order_num)
        basic_order(account=self.account, symbol=self.symbol, action='BUY', number=order_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        with open(r'/record.txt', 'a') as f:
            f.write('up      in, time:{}, fund:{}, symbol:{}, order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))
        return order_num

    def down_in(self):
        fund = account_information(self.account)['available_funds']
        order_num = int(fund * self.lever / self.price)
        basic_order(account=self.account, symbol=self.symbol, action='SELL', number=order_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        with open(r'/record.txt', 'a') as f:
            f.write('down    in, time:{}, fund:{}, symbol:{}, order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))
        return order_num

    def up_to_down(self):
        # 平仓
        out_num = int(self.position)
        basic_order(account=self.account, symbol=self.symbol, action='SELL', number=out_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        # 这里需要休息3秒等待可用资金完成变更
        time.sleep(3)
        # 获取平仓完成后的可用资金
        fund = account_information(self.account)['available_funds']
        sell_num = int(fund * self.lever / self.price)
        # print(fund,sell_num)
        # 开仓
        basic_order(account=self.account, symbol=self.symbol, action='SELL', number=sell_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        order_num = sell_num
        pos_number = int(fund * self.lever / self.price)
        with open(r'/record.txt', 'a') as f:
            f.write('up to down, time:{}, fund:{}, symbol:{}, order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))
        return pos_number

    def down_to_up(self):
        # 平仓
        out_num = int(self.position)
        basic_order(account=self.account, symbol=self.symbol, action='BUY', number=out_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        # 这里需要休息3秒等待可用资金完成变更
        time.sleep(3)
        # 获取平仓完成后的可用资金
        fund = account_information(self.account)['available_funds']
        buy_num = int(fund * self.lever / self.price)
        # print(fund,buy_num)
        # 开仓
        basic_order(account=self.account, symbol=self.symbol, action='BUY', number=buy_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        order_num = buy_num
        pos_number = int(fund * self.lever / self.price)
        with open(r'/record.txt', 'a') as f:
            f.write('down to up, time:{}, fund:{}, symbol:{}, order number:{}\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))
        return pos_number

    def close_up(self):
        fund = account_information(self.account)['available_funds']
        order_num = int(self.position)
        basic_order(account=self.account, symbol=self.symbol, action='SELL', number=order_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        with open(r'/record.txt', 'a') as f:
            f.write('Close   up, time:{}, fund:{}, symbol:{}, order number:{}\n\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))

    def close_down(self):
        fund = account_information(self.account)['available_funds']
        order_num = int(self.position)
        basic_order(account=self.account, symbol=self.symbol, action='BUY', number=order_num,
                    multiplier=self.multiplier, endtime=self.endtime, exchange=self.exchange)
        with open(r'/record.txt', 'a') as f:
            f.write('Close down, time:{}, fund:{}, symbol:{}, order number:{}\n\n'.format(
                pd.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), int(fund), self.symbol, order_num))
