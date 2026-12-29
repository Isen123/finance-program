import os
import time
import numpy as np
import pandas as pd
import datetime

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 10)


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
        upShd = round(min(goal_iter['high'] / goal_iter['close'],goal_iter['high'] / goal_iter['open']), 4)
        dnShd = round(min(goal_iter['close'] / goal_iter['low'],goal_iter['open'] / goal_iter['low']), 4)
        net_shadow=upShd-dnShd
        d2R = round(next_iter['close'] / next_iter['open'], 4)
        d2mH = round(next_iter['high'] / next_iter['open'], 4)
        d2mL = round(next_iter['low'] / next_iter['open'], 4)
        df_return = pd.DataFrame([[swap, d1R, upShd, dnShd,net_shadow, d2R, d2mH, d2mL]],
                                 columns=['swap', 'd1R', 'upShd', 'dnShd','netShd', 'd2R', 'd2mH', 'd2mL'])
    else:
        df_return = pd.DataFrame()
    # print(d1R, d2R, d2mH, d2mL)
    # print(df_return)
    return df_return


def analyse_one_time(t, hour_bar, view_num):
    if hour_bar == 24:
        bar = '1d'
    elif hour_bar == 1:
        bar = '1h'
    swap_list = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                           r'tabase\data\BTC\swap\all_swap\{}'.format(bar)):
        swap_list.append(name)
    df = pd.DataFrame()
    for swap in swap_list:
        dfx = analyse_one_time_one_swap(t, bar, swap)
        if not dfx.empty:
            df = pd.concat([df, dfx], ignore_index=True)
    # print(df)
    #第一天各类排行榜
    print(t)
    # #回落榜
    # df_upShd = df.loc[df['d1R'] > 1.01]
    # df_upShd = df_upShd.sort_values(by='upShd', ascending=False)
    # print('回落榜')
    # print(df_upShd)
    # # upShd_swap_list = list(df_upShd.iloc[0:10]['swap'])
    # # print(upShd_swap_list)
    # #反弹榜
    # df_dnShd = df.loc[df['d1R'] < 0.99]
    # df_dnShd = df_dnShd.sort_values(by='dnShd', ascending=False)
    # print('反弹榜')
    # print(df_dnShd)
    # # dnShd_swap_list = list(df_dnShd.iloc[0:10]['swap'])
    # # print(dnShd_swap_list)
    # #涨幅榜
    # df_up = df.sort_values(by='d1R', ascending=False)
    # print(df_up)
    # #跌幅榜
    # df_down = df.sort_values(by='d1R', ascending=True)
    # print(df_down)
    #净影系数榜
    print('净影系数榜')
    df_netShd = df.sort_values(by='netShd', ascending=False)
    print(df_netShd)



    # long_swap_list = list(df.iloc[0:view_num]['swap'])
    # for num in range(view_num):
    #     long_swap_list[num] = long_swap_list[num].split('-')[0]
    # long_d1R_list = list(df.iloc[0:view_num]['d1R'])
    # long_d2R_list = list(df.iloc[0:view_num]['d2R'])
    # long_MDD = list(df.iloc[0:view_num]['d2mL'])
    # # print(long_swap_list, long_d1R_list, long_d2R_list, long_MDD)

    # short_swap_list = list(df.iloc[0:view_num]['swap'])
    # for num in range(view_num):
    #     short_swap_list[num] = short_swap_list[num].split('-')[0]
    # short_d1R_list = list(df.iloc[0:view_num]['d1R'])
    # short_d2R_list = list(df.iloc[0:view_num]['d2R'])
    # short_MDD = list(df.iloc[0:view_num]['d2mH'])
    # # print(short_swap_list, short_d1R_list, short_d2R_list, short_MDD)
    # df_return = pd.DataFrame([[t, long_swap_list, long_d1R_list, long_d2R_list, long_MDD,
    #                            short_swap_list, short_d1R_list, short_d2R_list, short_MDD]],
    #                          columns=['time', 'LSwaps', 'Ld1Rs', 'Ld2Rs', 'LMDD',
    #                                   'SSwaps', 'Sd1Rs', 'Sd2Rs', 'SMDD'])
    # print(df_return)
    # return df_return


def analyse_all_time(startT, endT, hour_bar, view_num):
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
    analyse_one_time(t_list[0], hour_bar, view_num)
    # #生成df
    # df = pd.DataFrame()
    # for t in t_list:
    #     print(t)
    #     dfx = analyse_one_time(t, hour_bar, view_num)
    #     df = pd.concat([df, dfx], ignore_index=True)
    # #计算收益
    # for index, row in df.iterrows():
    #     long_get = round(np.mean(row['Ld2Rs']), 4)
    #     short_get = round(2 - np.mean(row['Sd2Rs']), 4)
    #     hedge_get = (long_get + short_get) / 2
    #     # print(long_get, short_get, hedge_get)
    #     df.loc[index, 'get'] = hedge_get
    # df['cum'] = df['get'].cumprod()
    # print(df)


if __name__ == '__main__':
    analyse_all_time('2025-01-01 00:00:00', '2025-01-30 00:00:00', 24, 3)
