import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)

'''
1.回测策略：1分钟支持影线>0.1%且反对影线<0.03%则做空，此外还可对前涨跌做要求
2.回测维度：杠杆倍数（lever），仓位比率（position），支持影线（yesShadow），反对影线（noShadow）
交易所（exchange），交易方向（direction）
3.简称标准：
4.计算标准：所有比率以0为盈亏分界点，所有时间以1bar为衡量标准
5.策略特定名词解释：direction三个方向为long,short,both
'''

def analyse_oneSit_oneSwap(startT,endT,name, bar, lever,position,yesShadow, noShadow,exchange):
    # 读取k线df
    df0 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_dat'
                      r'abase\data\btc_bnc\swap\all_swap\{}\{}'.format(bar, name))
    df0['time'] = pd.to_datetime(df0['time'])
    startT = pd.to_datetime(startT)
    endT = pd.to_datetime(endT)
    df1=df0[df0['time'] <= endT]
    df1=df1[df1['time'] >= startT]
    df1.reset_index(inplace=True, drop=True)
    df1['change']=(df1['close']/df1['close'].shift(1)-1)*100
    for index, row in df1.iterrows():
        ind1=max(row['close'],row['open'])
        ind2 = min(row['close'], row['open'])
        highShadow=row['high']/ind1
        df1.loc[index,'highShadow']= (highShadow-1)*100
        lowShadow =  ind2/row['low']
        df1.loc[index, 'lowShadow'] = (lowShadow-1)*100
        df1.loc[index, 'longIndex'] = (ind2-row['low'])/(row['high']-ind2+0.0000000000000001)
        df1.loc[index, 'shotIndex'] = (row['high']-ind1)/(ind1-row['low']+0.0000000000000001)
        # df1.loc[index, 'newShadow1'] = (lowShadow - 1) * 100
    for index, row in df1.iterrows():
        if row['longIndex']>yesShadow:
            df1.loc[index,'long']='yes!!!'
    for index, row in df1.iterrows():
        if row['shotIndex']>yesShadow:
            df1.loc[index,'shot']='yes!!!'
    print(df1)


if __name__ == '__main__':
    analyse_oneSit_oneSwap('2025-12-01 00:00:00','2025-12-01 13:26:00','BTCUSDC',
                           '1m','100',0.5,1.2,0.03,'bnc')
