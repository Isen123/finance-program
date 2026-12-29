import os
import time
import numpy as np
import pandas as pd
import datetime

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)


def analyse_one_time_one_swap(t, bar, swap):
    try:
        df_swap = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\BTC\swap\all_swap\{}\{}'.format(bar, swap))
        df_swap['time'] = pd.to_datetime(df_swap['time'])
    except:
        df_swap = pd.DataFrame()
    # print(df_swap)
    #检测是否期间内有目标日期
    try:
        goal_index = df_swap[df_swap['time'] == t].index[0]
    except:
        goal_index = None
    # print(goal_index)
    if goal_index:
        goal_iter = df_swap.loc[goal_index]
        next_iter = df_swap.loc[goal_index + 1]
        # print(goal_iter)
        # print(next_iter)
        d1R = round(goal_iter['close'] / goal_iter['open'], 4)
        d2R = round(next_iter['close'] / next_iter['open'], 4)
        maxH = round(next_iter['high'] / next_iter['open'], 4)
        maxL = round(next_iter['low'] / next_iter['open'], 4)
    else:
        d1R = d2R = maxH = maxL = None
    # print(d1R, d2R, maxH, maxL)
    return d1R, d2R, maxH, maxL


def analyse_one_time(t, hour_bar, buy_num):
    if hour_bar == 24:
        bar = '1d'
    elif hour_bar == 1:
        bar = '1h'
    swap_list = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                           r'tabase\data\BTC\swap\all_swap\{}'.format(bar)):
        swap_list.append(name)
    df = pd.DataFrame(swap_list, columns=['swap'])
    for index, row in df.iterrows():
        d1R, d2R, maxH, maxL = analyse_one_time_one_swap(t, bar, row['swap'])
        df.loc[index, 'd1R'] = d1R
        df.loc[index, 'd2R'] = d2R
        df.loc[index, 'maxH'] = maxH
        df.loc[index, 'maxL'] = maxL
    df = df.dropna()
    #第一天跌幅榜
    df = df.sort_values(by='d1R', ascending=True)
    # print(df)
    long_swap_list = list(df.iloc[0:buy_num]['swap'])
    for num in range(buy_num):
        long_swap_list[num] = long_swap_list[num].split('-')[0]
    long_d1R_list = list(df.iloc[0:buy_num]['d1R'])
    long_d2R_list = list(df.iloc[0:buy_num]['d2R'])
    long_MDD = list(df.iloc[0:buy_num]['maxL'])
    # print(long_swap_list, long_d1R_list, long_d2R_list, long_MDD)
    #第一天涨幅榜
    df = df.sort_values(by='d1R', ascending=False)
    short_swap_list = list(df.iloc[0:buy_num]['swap'])
    for num in range(buy_num):
        short_swap_list[num] = short_swap_list[num].split('-')[0]
    short_d1R_list = list(df.iloc[0:buy_num]['d1R'])
    short_d2R_list = list(df.iloc[0:buy_num]['d2R'])
    short_MDD = list(df.iloc[0:buy_num]['maxH'])
    # print(short_swap_list, short_d1R_list, short_d2R_list, short_MDD)
    df_return = pd.DataFrame([[t, long_swap_list, long_d1R_list, long_d2R_list, long_MDD,
                               short_swap_list, short_d1R_list, short_d2R_list, short_MDD]],
                             columns=['time', 'LSwaps', 'Ld1Rs', 'Ld2Rs', 'LMDD',
                                      'SSwaps', 'Sd1Rs', 'Sd2Rs', 'SMDD'])
    # print(df_return)
    return df_return


def analyse_all_time(startT, endT, hour_bar, buy_num):
    # 遍历时间
    t_list = []
    startT = pd.to_datetime(startT)  # 字符串转时间格式
    endT = pd.to_datetime(endT)
    # print(type(startT))
    t_list.append(startT)
    # print(t_list)
    tx = startT
    while True:
        tx = tx + datetime.timedelta(hours=hour_bar)
        # print(t_list)
        if tx > endT:
            break
        t_list.append(tx)
        # print(t_list)
    df = pd.DataFrame()
    #生成df
    for t in t_list:
        print(t)
        dfx = analyse_one_time(t, hour_bar, buy_num)
        df = pd.concat([df, dfx], ignore_index=True)
    #计算收益
    for index, row in df.iterrows():
        long_get = round(np.mean(row['Ld2Rs']), 4)
        short_get = round(2 - np.mean(row['Sd2Rs']), 4)
        hedge_get = (long_get + short_get) / 2
        # print(long_get, short_get, hedge_get)
        df.loc[index, 'get'] = hedge_get
    df['cum'] = df['get'].cumprod()
    print(df)


if __name__ == '__main__':
    analyse_all_time('2025-01-01 00:00:00', '2025-02-01 00:00:00', 24, 3)
