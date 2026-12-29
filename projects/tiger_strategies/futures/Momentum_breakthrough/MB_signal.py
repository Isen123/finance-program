import pandas as pd
from tigeropen.common.consts import BarPeriod
from tigeropen.examples.quote_client_demo import openapi_client

# 显示所有列(参数设置为None代表显示所有行，也可以自行设置数字)
pd.set_option('display.max_columns', None)
# 显示所有行
pd.set_option('display.max_rows', None)
# 禁止自动换行(设置为Flase不自动换行，True反之)
pd.set_option('expand_frame_repr', False)


def sig(num, name):
    df = openapi_client.get_future_bars(['{}'.format(name)], period=BarPeriod.ONE_MINUTE,
                                        begin_time=-1, end_time=-1, limit=100)
    df['time'] = pd.to_datetime(df['latest_time'], unit='ms', origin=pd.Timestamp('1970-01-01 08:00:00'))
    df = df[['time', 'open', 'close', 'high', 'low', 'volume']]
    df = df.iloc[::-1]
    df['TP'] = (df['high'] + df['low'] + df['close']) / 3
    # up逻辑
    condition1 = df['TP'] > df['TP'].shift(1)
    df.loc[condition1, 'up_signal'] = 'up in!'
    for i in range(2, num + 1):
        condition = df['TP'] < df['TP'].shift(i)
        df.loc[condition, 'up_signal'] = 'no'
    # down逻辑
    condition1 = df['TP'] < df['TP'].shift(1)
    df.loc[condition1, 'down_signal'] = 'down in!'
    for i in range(2, num + 1):
        condition = df['TP'] > df['TP'].shift(i)
        df.loc[condition, 'down_signal'] = 'no'
    up_sig = df.iloc[-1]['up_signal']
    down_sig = df.iloc[-1]['down_signal']
    # print(df)
    return up_sig, down_sig

# a = sig(5,'MES2006')
# print(a)
