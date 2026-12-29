import pandas as pd
import datetime
from copy import deepcopy
import os
import copy

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def whole_clean(stockLong, stockPut, rateLong, ratePut, basicInPer):
    """整体整理"""
    '''整理df'''
    df1 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\volatil'
                      r'ityHedge_stratege\VH_data\{}_new'.format(stockLong))
    df2 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\volatil'
                      r'ityHedge_stratege\VH_data\{}_new'.format(stockPut))
    del df1['volume'], df2['volume']
    df1.rename(columns={'high': '{}_H'.format(stockLong), 'low': '{}_L'.format(stockLong),
                        'close': '{}_C'.format(stockLong), 'open': '{}_O'.format(stockLong)}, inplace=True)
    df2.rename(columns={'high': '{}_H'.format(stockPut), 'low': '{}_L'.format(stockPut),
                        'close': '{}_C'.format(stockPut), 'open': '{}_O'.format(stockPut)}, inplace=True)
    del df1['{}_C'.format(stockLong)], df1['{}_O'.format(stockLong)], \
        df2['{}_C'.format(stockPut)], df2['{}_O'.format(stockPut)]

    df = pd.merge(df1, df2, on='time')
    low = df.iloc[0]['{}_L'.format(stockLong)]
    high = df.iloc[0]['{}_H'.format(stockLong)]
    '''计算买入信号'''
    for index, row in df.iterrows():
        if row['{}_L'.format(stockLong)] < low:
            df.loc[index, 'newL'] = 'newLow'
            low = row['{}_L'.format(stockLong)]
        if row['{}_H'.format(stockLong)] > high:
            high = row['{}_H'.format(stockLong)]
        if (1 + basicInPer * rateLong) < high / row['{}_L'.format(stockLong)]:
            df.loc[index, 'newL'] = 'newLow'
            low = row['{}_L'.format(stockLong)]
            high = row['{}_H'.format(stockLong)]
            df.loc[index, 'sit'] = 'lowRe'

        df.loc[index, 'low_num'] = low
        df.loc[index, 'high_num'] = high
        premium = row['{}_H'.format(stockLong)] / low
        df.loc[index, 'premium'] = premium
        if premium > basicInPer * rateLong + 1:
            df.loc[index, 'signal'] = 'buy_in'
    del df['high_num'], df['low_num']
    '''计算买入收益'''
    perLong = ratePut / (ratePut + rateLong)
    perPut = rateLong / (ratePut + rateLong)
    print('stockLong买入溢价：{}'.format(1 + basicInPer * rateLong))
    print('stockLong占比{}---stockPut占比{}'.format(perLong, perPut))
    return df


def vh_analyse(stockLong, stockPut, rateLong, ratePut, basicInPer):
    """分析各种倍率vix股票组合的对冲收益"""
    df = whole_clean(stockLong, stockPut, rateLong, ratePut, basicInPer)
    '''片段营收计算'''
    part_starIndex = 0
    part_longPrice = 0
    part_putPrice = 0
    for index, row in df.iterrows():
        if row['signal'] == 'buy_in':
            part_longPrice = (1 + basicInPer * rateLong) / row['premium'] * row['{}_H'.format(stockLong)]
            part_putPrice = row['premium'] * row['{}_L'.format(stockPut)] / (1 + basicInPer * rateLong)
            # df.loc[index, 'longPrice'] = part_longPrice
            # df.loc[index, 'putPrice'] = part_putPrice
            part_starIndex = index
            break
    print(part_putPrice, part_longPrice)
    dfx = copy.copy(df)
    dfx = dfx[part_starIndex:]
    for index, row in dfx.iterrows():
        putMaxProfit = row['{}_H'.format(stockPut)] / part_putPrice
        longMinProfit = row['{}_L'.format(stockLong)] / part_longPrice
        dfx.loc[index, 'yields'] = putMaxProfit + longMinProfit - 2
        putMinProfit = row['{}_L'.format(stockPut)] / part_putPrice
        longMaxProfit = row['{}_H'.format(stockLong)] / part_longPrice
        dfx.loc[index, 'yieldsA'] = putMinProfit + longMaxProfit - 2

    print(dfx)

    print(df)


if __name__ == '__main__':
    vh_analyse('VIXY', 'SVIX', 1, 1, 0.4)
