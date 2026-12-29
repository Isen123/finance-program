import os
import time
import numpy as np
import pandas as pd
import datetime
from dateutil.relativedelta import relativedelta

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 1000)
# pd.options.display.float_format = '{:.4f}'.format

"""
改进：
单日回测会用两天数据，连续的多日则会出现重复调用
"""


def p0_analyse_precondition(startT, endT, hour_bar):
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
    # 遍历合约
    if hour_bar == 24:
        bar = '1d'
    elif hour_bar == 1:
        bar = '1h'
    swapDf_list = []
    swap_fail_list = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                           r'tabase\data\BTC\swap\all_swap\{}'.format(bar)):
        try:
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\BTC\swap\all_swap\{}\{}'.format(bar, name))
            dfx['swap'] = name
            swapDf_list.append(dfx)
        except:
            swap_fail_list.append(name)
    # print(swapDf_list)
    print('未纳入统计：{}'.format(swap_fail_list))
    return t_list, swapDf_list


def p1_analyse_netShadow(swapDf_list, t_list, hour_bar, netShadowList):
    p1a_analyse_netShadow_one_time(swapDf_list, t_list[0], hour_bar, netShadowList)  #实验行===========================
    df0 = pd.DataFrame()
    for t in t_list:
        dfx = p1a_analyse_netShadow_one_time(swapDf_list, t, hour_bar, netShadowList)[0]
        df0 = pd.concat([df0, dfx], ignore_index=True)
    for netShadow in netShadowList:
        df0['{}CumGet'.format(netShadow)] = df0['{}R'.format(netShadow)].cumprod()
    for netShadow in netShadowList:
        df0['{}avCumGet'.format(netShadow)] = df0['{}avR'.format(netShadow)].cumprod()
    print(df0)


def p1a_analyse_netShadow_one_time(swapDf_list, t, hour_bar, netShadowList):
    if hour_bar == 24:
        bar = '1d'
    elif hour_bar == 1:
        bar = '1h'
    # print(swapDf_list)
    df0 = pd.DataFrame()
    # dfx = p1b_analyse_one_time_one_swap(t, bar, swapDf_list[3])  #实验行======================================
    for swapDf in swapDf_list:
        dfx = p1b_analyse_one_time_one_swap(t, bar, swapDf)
        if not dfx.empty:
            df0 = pd.concat([df0, dfx], ignore_index=True)
    # 第一天各类排行榜
    df_netShd = df0.sort_values(by='netShd', ascending=False)
    df_netShd.reset_index(inplace=True, drop=True)
    #构建新df
    df_return = pd.DataFrame()
    df_return.loc[0, 'time'] = t
    for netShadow in netShadowList:
        df_netShd.loc[df_netShd['netShd'] > netShadow, '{}ntShd'.format(netShadow)] = 'short'
        df_netShd.loc[df_netShd['netShd'] < -netShadow, '{}ntShd'.format(netShadow)] = 'long'
    # print(t)
    # print('净影系数榜:')
    # print(df_netShd)
    #具体细节df---------------------------------------------------------------
    for netShadow in netShadowList:
        #做空
        short_d2R_list = df_netShd.loc[df_netShd['{}ntShd'.format(netShadow)] == 'short']['d2R']
        if len(short_d2R_list) == 0:
            short_d2R_ave = 1
        else:
            # print(sum(short_d2R_list), len(short_d2R_list))
            short_d2R_ave = 2 - round(sum(short_d2R_list) / len(short_d2R_list), 4)
        # print(short_d2R_ave)
        #做多
        long_d2R_list = df_netShd.loc[df_netShd['{}ntShd'.format(netShadow)] == 'long']['d2R']
        if len(long_d2R_list) == 0:
            long_d2R_ave = 1
        else:
            long_d2R_ave = round(sum(long_d2R_list) / len(long_d2R_list), 4)
        # print(long_d2R_ave)
        df_return.loc[0, '{}sGet'.format(netShadow)] = short_d2R_ave
        # df_return.loc[0, '{}shtNum'.format(netShadow)] = len(short_d2R_list)
        df_return.loc[0, '{}lGet'.format(netShadow)] = long_d2R_ave
        # df_return.loc[0, '{}lngNum'.format(netShadow)] = len(long_d2R_list)
        if len(short_d2R_list) + len(long_d2R_list) != 0:
            # print(len(short_d2R_list) + len(long_d2R_list))
            df_return.loc[0, '{}R'.format(netShadow)] = ((long_d2R_ave * len(long_d2R_list) +
                                                          short_d2R_ave * len(short_d2R_list)) /
                                                         (len(short_d2R_list) + len(long_d2R_list)))
            df_return.loc[0, '{}avR'.format(netShadow)] = (long_d2R_ave + short_d2R_ave) / 2
        else:
            df_return.loc[0, '{}R'.format(netShadow)] = 1
            df_return.loc[0, '{}avR'.format(netShadow)] = 1

    # print()
    # print(df_return)
    return df_return, df_netShd


def p1b_analyse_one_time_one_swap(t, bar, df_swap):
    # print(df_swap)
    # 检测是否期间内有目标日期
    try:
        df_swap['time'] = pd.to_datetime(df_swap['time'])
        goal_index = df_swap[df_swap['time'] == t].index[0]
    except:
        goal_index = None
    # print(goal_index)
    if goal_index:
        df_swap['d1R'] = round(df_swap['close'] / df_swap['close'].shift(1), 4)
        df_swap['d2R'] = round(df_swap['close'].shift(-1) / df_swap['close'], 4)
        df_swap['upShd1'] = df_swap['high'] / df_swap['close']
        df_swap['upShd2'] = df_swap['high'] / df_swap['open']
        df_swap['upShd'] = round(df_swap[['upShd1', 'upShd2']].min(axis=1), 4)
        df_swap['dnShd1'] = df_swap['close'] / df_swap['low']
        df_swap['dnShd2'] = df_swap['open'] / df_swap['low']
        df_swap['dnShd'] = round(df_swap[['dnShd1', 'dnShd2']].min(axis=1), 4)
        del df_swap['upShd1'], df_swap['upShd2'], df_swap['dnShd1'], df_swap['dnShd2']
        df_swap['ntShd'] = df_swap['upShd'] - df_swap['dnShd']
        #平均net shadow
        df_swap['upShd3'] = round((df_swap['upShd'] + df_swap['upShd'].shift(1) + df_swap['upShd'].shift(2)) / 3, 4)
        df_swap['dnShd3'] = round((df_swap['dnShd'] + df_swap['dnShd'].shift(1) + df_swap['dnShd'].shift(2)) / 3, 4)
        df_swap['ntShd3'] = df_swap['upShd3'] - df_swap['dnShd3']
        swap = df_swap.loc[0, 'swap']
        goal_iter = df_swap.loc[goal_index]
        next_iter = df_swap.loc[goal_index + 1]
        # print(goal_iter)
        # print(next_iter)
        d1R = goal_iter['close'] / goal_iter['open']
        # upShd = round(min(goal_iter['high'] / goal_iter['close'], goal_iter['high'] / goal_iter['open']), 4)
        # dnShd = round(min(goal_iter['close'] / goal_iter['low'], goal_iter['open'] / goal_iter['low']), 4)
        upShd = goal_iter['upShd']
        dnShd = goal_iter['dnShd']
        net_shadow = goal_iter['ntShd']  #单日net shadow算法
        # net_shadow = goal_iter['ntShd3']  # 多日net shadow算法
        d2R = next_iter['close'] / next_iter['open']
        d2mH = next_iter['high'] / next_iter['open']
        d2mL = next_iter['low'] / next_iter['open']
        df_return = pd.DataFrame([[swap, d1R, upShd, dnShd, net_shadow, d2R, d2mH, d2mL]],
                                 columns=['swap', 'd1R', 'upShd', 'dnShd', 'netShd', 'd2R', 'd2mH', 'd2mL'])
    else:
        df_return = pd.DataFrame()
    # print(d1R, d2R, d2mH, d2mL)
    # print(df_swap)
    # print(df_return)
    return df_return


def p2_analyse_nDayLimit():
    pass


def p99_analyse_sell():
    pass


def analyse_oneBar_allTime(startT, endT, hour_bar, netShadowList, nDayLimitList, maxHoldBarList, stopProfitRateList):
    """影线法"""
    '''前置条件'''
    #p0:时间列表计算与合约列表筛选
    t_list, swapDf_list = p0_analyse_precondition(startT, endT, hour_bar)
    '''买入条件：netShadow, nDayLimit'''
    #p1:netShadow筛选
    p1_analyse_netShadow(swapDf_list, t_list, hour_bar, netShadowList)

    '''卖出条件：maxHoldBar, stopProfitRate'''
    pass


def ls():
    start = pd.to_datetime('2024-06-01 00:00:00')
    end = start + relativedelta(months=1)
    for i in range(6):
        print('{}---------------------------------{}'.format(start, end))
        analyse_oneBar_allTime(str(start), str(end), 24,
                               [0.05, 0.08, 0.1, 0.15], [[3, 1.5], [5, 1.5]],
                               [1, 3, 999], [1.25, 999])
        start = start + relativedelta(months=1)
        end = end + relativedelta(months=1)


if __name__ == '__main__':
    # t1 = datetime.datetime.now()
    analyse_oneBar_allTime('2025-01-01 00:00:00', '2025-01-03 00:00:00', 24,
                           [0.05, 0.08, 0.1, 0.15], [[3, 1.5], [5, 1.5]],
                           [1, 3, 999], [1.25, 999])
    # print(datetime.datetime.now() - t1)
    # ls()
