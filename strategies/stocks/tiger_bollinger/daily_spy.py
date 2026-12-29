from urllib.request import urlopen
import pandas as pd
import os

'''
布林线计算：
（2）计算MA
MA指标=N日内的收盘价之和÷N
（2）计算标准差MD
MD=平方根（N-2）日的（C－MA指标）的两次方之和除以N
（3）计算MB、UP、DN线
MB=（N－2）日的MA
UP=MB+k×MD
DN=MB－k×MD
（K为参数，可根据股票的特性来做相应的调整，一般默认为2）
'''

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.float_format', lambda x: '%.2f' % x)
df = pd.read_csv(r'C:\Users\17720\Desktop\Python\America_strategy\Average_Boll\SPY')
boll=13
MA_num='MA指标{}'.format(boll)
df[MA_num] = df['close'].rolling(boll).mean()
df['top'] = df[MA_num] + 2 * df['close'].rolling(boll).std()
df['bottom'] = df[MA_num] - 2 * df['close'].rolling(boll).std()
# df = df.dropna(how='any')

'''做多开仓'''
condition1_0 = df['open'] > df[MA_num]
condition1_1 = df['open'] < df['top']
condition2_0 = df['close'].shift(1) > df[MA_num].shift(1)
condition3_0 = df['close'].shift(2) < df[MA_num].shift(2)
condition4_0 = df['close'].shift(3) < df[MA_num].shift(3)
condition5_0 = df['close'].shift(4) < df[MA_num].shift(4)
condition2_1 = df['open'].shift(1) > df[MA_num].shift(1)
condition3_1 = df['open'].shift(2) < df[MA_num].shift(2)
condition4_1 = df['open'].shift(3) < df[MA_num].shift(3)
condition5_1 = df['open'].shift(4) < df[MA_num].shift(4)
condition1=condition1_0 & condition1_1
condition2 = condition2_0 & condition2_1
condition3 = condition3_0 & condition3_1
condition4 = condition4_0 & condition4_1
condition5 = condition5_0 & condition5_1
df.loc[condition1 & condition2 & (condition3 | condition4 | condition5), 'start_in'] = 1
print(df)
