import pandas as pd
from tigeropen.common.consts import BarPeriod
from tigeropen.examples.quote_client_demo import openapi_client

# 显示所有列(参数设置为None代表显示所有行，也可以自行设置数字)
pd.set_option('display.max_columns', None)
# 显示所有行
pd.set_option('display.max_rows', None)
# 禁止自动换行(设置为Flase不自动换行，True反之)
pd.set_option('expand_frame_repr', False)

'''
TP=（最高价+最低价+收盘价）÷3
MA指标=近N日收盘价的累计之和÷N
MD=近N日（MA指标－收盘价）的累计之和÷N
CCI指标（N日）=（TP－MA指标）÷MD÷0.015
0.015为计算系数，N为计算周期
'''


def sig(MA_num, name):
    df = openapi_client.get_future_bars(['{}'.format(name)], period=BarPeriod.ONE_MINUTE, begin_time=-1, end_time=-1,
                                        limit=100)
    df['time'] = pd.to_datetime(df['latest_time'], unit='ms', origin=pd.Timestamp('1970-01-01 08:00:00'))
    df = df[['time', 'open', 'close', 'high', 'low', 'volume']]
    df = df.iloc[::-1]
    MA = 'MA指标{}'.format(MA_num)
    df[MA] = df['close'].rolling(MA_num).mean()
    df['TP'] = (df['high'] + df['low'] + df['close']) / 3
    a = 0
    for i in range(0, MA_num):
        a += abs(df['TP'].shift(i) - df['TP'].rolling(MA_num).mean())
    df['MD'] = a / MA_num
    df['CCI指标'] = (df['TP'] - df[MA]) / df['MD'] / 0.015
    CCI = df.iloc[-1]['CCI指标']
    last_CCI = df.iloc[-2]['CCI指标']
    # print(df)
    return CCI, last_CCI

# a=sig(14,'MES2006')
# print(a)
