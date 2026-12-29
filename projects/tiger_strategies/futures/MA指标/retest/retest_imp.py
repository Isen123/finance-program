import pandas as pd
import os

# 显示所有列(参数设置为None代表显示所有行，也可以自行设置数字)
pd.set_option('display.max_columns', None)
# 显示所有行
pd.set_option('display.max_rows', None)
# 禁止自动换行(设置为Flase不自动换行，True反之)
pd.set_option('expand_frame_repr', False)

# 自变量：MA指标，标准差系数，日期，out_radio

def retest(df, MA_num):
    MA = 'MA指标{}'.format(MA_num)
    df[MA] = df['close'].rolling(MA_num).mean()
    condition1 = df['close'] < df['MA指标{}'.format(MA_num)]
    condition2 = df['close'].shift(1) > df['MA指标{}'.format(MA_num)]
    sell_condition = condition2 & condition1
    df.loc[condition1 & condition2, 'signal'] = 'sell it!'
    df.loc[condition1 & condition2, 'signal2'] = 'sell it!'
    condition1 = df['close'] > df['MA指标{}'.format(MA_num)]
    condition2 = df['close'].shift(1) < df['MA指标{}'.format(MA_num)]
    buy_condition = condition2 & condition1
    df.loc[condition1 & condition2, 'signal'] = 'buy it!'
    df.loc[condition1 & condition2, 'signal2'] = 'buy it!'
    condition1 = df['close'] > df['MA指标{}'.format(MA_num)]
    condition2 = df['open'] > df['MA指标{}'.format(MA_num)]
    condition3 = df['low'].shift(1) < df['MA指标{}'.format(MA_num)]
    df.loc[condition1 & condition2 & condition3, 'circle'] = 'circle buy!'
    condition1 = df['close'] < df['MA指标{}'.format(MA_num)]
    condition2 = df['open'] < df['MA指标{}'.format(MA_num)]
    condition3 = df['low'].shift(1) > df['MA指标{}'.format(MA_num)]
    df.loc[condition1 & condition2 & condition3, 'circle'] = 'circle sell!'
    df['increase'] = 5 * (df['MA指标{}'.format(MA_num)] - df['MA指标{}'.format(MA_num)].shift(1)) / df['MA指标{}'.format(MA_num)]
    df['signal'].fillna(method='ffill', inplace=True)
    df.loc[df['signal'] == 'sell it!', 'increase'] = -df.loc[df['signal'] == 'sell it!', 'increase']
    df['increase'] = df['increase'] + 1
    df.loc[df['signal2'] == 'sell it!', 'increase'] = 0.998
    df.loc[df['signal2'] == 'buy it!', 'increase'] = 0.998
    df.loc[df['circle'] == 'circle buy!', 'increase'] = 0.996
    df.loc[df['circle'] == 'circle sell!', 'increase'] = 0.996
    df = df.dropna(subset=['signal'], how='any')
    df['value'] = df['increase'].cumprod()
    result = df.iloc[-1]['value']
    print(df)
    return result


# df = pd.read_csv(r'C:\Users\17720\Desktop\Python\Tiger\API\retest\histoy\MES\2020-01-10')
# retest(df, 13)

for root,dirs,files in os.walk(r"C:\Users\17720\Desktop\Python\Tiger\API\retest\histoy\MES"):
    for num in range(30, 50):
        for file in files:
            df=pd.read_csv(os.path.join(root,file))
            a=retest(df,num)
            print('{}--{} = {}'.format(num,os.path.join(file),a))
            with open(r'C:\Users\17720\Desktop\Python\Tiger\API\retest\MES_result.txt', 'a') as f:
                f.write('{}--{} = {}\n'.format(num,os.path.join(file),a))
