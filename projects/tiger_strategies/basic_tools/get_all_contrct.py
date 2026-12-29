from tigeropen.examples.quote_client_demo import openapi_client
import pandas as pd
from tigeropen.trade.trade_client import TradeClient

# 显示所有列(参数设置为None代表显示所有行，也可以自行设置数字)
pd.set_option('display.max_columns', None)
# 显示所有行
pd.set_option('display.max_rows', None)
# 禁止自动换行(设置为Flase不自动换行，True反之)
pd.set_option('expand_frame_repr', False)

# a = openapi_client.get_future_contracts('CBOT')
a = TradeClient.get_contracts('APPL',  currency=None, exchange=None)
print(a)


"""
参数

symbol: 股票代码或股票代码列表
sec_type: 目前只支持 STK
currency: 交易货币
exchange: 交易所代码
"""