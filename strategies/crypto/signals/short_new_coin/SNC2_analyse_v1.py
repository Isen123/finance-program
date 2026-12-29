import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
规则：开盘一定时间后做空
回测维度：买入时机，卖出时机（止盈率，止损率，最大持有时间），杠杆倍数，仓位比率，bar
'''


def analyse_oneSit_oneSwap(name, bar, lever, position, stopProfit, stopLoss, maxHoldBar):
    #读取k线df
    df0 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_dat'
                      r'abase\data\btc_bnc\swap\all_swap\{}\{}'.format(bar, name))
    df0['time'] = pd.to_datetime(df0['time'])
    # 读取资金费df
    df_funding = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\data\btc'
                             r'_bnc\funding_rate\{}'.format(name))
    df_funding['time'] = pd.to_datetime(df_funding['time'])
    df_funding = df_funding.sort_values(by='time', ascending=True)
    del df_funding['symbol'], df_funding['fundingIntervalHours'], df_funding['markPrice']
    df_funding.rename(columns={'lastFundingRate': 'fund'}, inplace=True)
    # 融合k线df和资金费df
    df0 = pd.merge(df0, df_funding, how='left', on='time')
    df0 = df0.fillna(0)
    # print(df0)
    '买入时机算法'
    # 开盘第二个bar买法
    shortIndex = 1
    '卖出时机和收益率算法（止盈率，止损率，杠杆，仓位，资金费，最大持有时间）'
    #根据最大持有bar截取df片段
    maxHoldIndex = shortIndex + maxHoldBar
    df_part = df0.iloc[shortIndex:maxHoldIndex].copy()
    df_part['cumFund'] = df_part['fund'].cumsum()
    #计算收益
    shortP = df0.iloc[shortIndex]['open']
    df_part['maxG'] = 1 - df_part['low'] / shortP + df_part['cumFund']
    df_part['minG'] = 1 - df_part['high'] / shortP + df_part['cumFund']
    df_part['CG'] = 1 - df_part['close'] / shortP + df_part['cumFund']
    # print(df_part)
    get = df_part.iloc[-1]['CG']
    longP = df_part.iloc[-1]['close']
    levGet = get * lever
    # print(get)
    for index, row in df_part.iterrows():
        # print(row['maxG'], row['minG'])
        goal_index = int(index)
        longT = row['time']
        # 止损
        if row['minG'] < stopLoss:
            get = stopLoss
            levGet = get * lever
            longP = shortP * (1 - stopLoss)
            break
        #爆仓(加杠杆）
        elif row['minG'] * lever < -1:
            levGet = -1
            get = levGet / lever
            longP = shortP * (1 + 1 / lever)
            break
        #止盈
        elif row['maxG'] > stopProfit:
            get = stopProfit
            levGet = get * lever
            longP = shortP * (stopProfit + 1)
            break
    posLevGet = levGet * position
    # print(get, posLevGet)
    #添加重要参数形成df
    minG = round(df_part['minG'].min(), 3)
    maxG = round(df_part['maxG'].max(), 3)
    shortT = df0.iloc[shortIndex]['time']
    # print(longT, goal_index)
    df_return = pd.DataFrame(
        [[name, shortT, longT, goal_index, shortP, longP, maxG, minG, get, levGet, posLevGet]],
        columns=['name', 'shortT', 'longT', 'HB', 'shortP', 'longP', 'maxG', 'minG', 'get', 'lvG', 'posLvG'])
    # print(df_return)
    return df_return


def analyse_oneSit_allSwap(startT, endT, bar, lever, position, stopProfit, stopLoss, maxHoldBar, swapDf_list=None):
    if swapDf_list:
        pass
    else:
        swapDf_list = []
        for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                               r'tabase\data\btc_bnc\swap\all_swap\{}'.format(bar)):
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\btc_bnc\swap\all_swap\{}\{}'.format(bar, name))
            dfx['swap'] = name
            swapDf_list.append(dfx)
    # print(swapDf_list)
    # 筛选合格时间
    startT = pd.to_datetime(startT)  # 字符串转时间格式
    endT = pd.to_datetime(endT)
    goalT_swap_list = []
    for dfs in swapDf_list:
        swapStartT = dfs.iloc[0]['time']
        swapStartT = pd.to_datetime(swapStartT)
        # print(swapStartT)
        if startT <= swapStartT < endT:
            goalT_swap_list.append(dfs.iloc[0]['swap'])
    # print(goalT_swap_list)
    # 构造df
    df = pd.DataFrame()
    for name in goalT_swap_list:
        df1 = analyse_oneSit_oneSwap(name, bar, lever, position, stopProfit, stopLoss, maxHoldBar)
        # if not df1.empty:
        df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='shortT', ascending=True)
    df.reset_index(inplace=True, drop=True)
    df['rate'] = df['posLvG'] + 1
    df['cumR'] = df['rate'].cumprod()
    # print('{}~{} {}bar {}lev {}pos {}stopPrft {}stopLoss {}mHB----------------------------'
    #       '-----'.format(startT, endT, bar, lever, position,
    #                      stopProfit, stopLoss, maxHoldBar))

    longT_list = []
    #计算同时持仓多少
    for index, row in df.iterrows():
        shortT = row['shortT']
        longT_list.append(row['longT'])
        holdNum = sum(1 for longT in longT_list if longT > shortT)
        df.loc[index, 'holdNum'] = holdNum
    del df['shortP'], df['longP']
    print(df)
    result = df.iloc[-1]['cumR']
    # print(result)
    return result


def analyse_allSit_allSwap_someT(startT, endT, bar, swapDf_list=None):
    if swapDf_list:
        pass
    else:
        swapDf_list = []
        for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                               r'tabase\data\btc_bnc\swap\all_swap\{}'.format(bar)):
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\btc_bnc\swap\all_swap\{}\{}'.format(bar, name))
            dfx['swap'] = name
            swapDf_list.append(dfx)
    df = pd.DataFrame()
    maxHoldBar_list = [48, 96, 192]
    lever_list = [1, 1.5, 2]
    position_list = [0.5, 0.7, 1]
    stopProfit_list = [0.3, 0.4, 0.5]
    stopLoss_list = [-0.1, -0.2, -0.3]
    calculateNum = len(maxHoldBar_list) * len(lever_list) * len(position_list) * len(stopProfit_list) * len(
        stopLoss_list)
    num = 0
    for maxHoldBar in maxHoldBar_list:
        for lever in lever_list:
            for position in position_list:
                for stopProfit in stopProfit_list:
                    for stopLoss in stopLoss_list:
                        num += 1
                        result = analyse_oneSit_allSwap(startT, endT, bar, lever, position,
                                                        stopProfit, stopLoss, maxHoldBar, swapDf_list)
                        # print('{}/{}  stopPrft{} stopLoss{} mH{} l{} p{} = {}'.format(
                        #     num, calculateNum, stopProfit, stopLoss, maxHoldBar, lever, position, result))
                        df.loc[num, 'message'] = 'stopPrft{} stopLoss{} mH{} l{} p{}'.format(
                            stopProfit, stopLoss, maxHoldBar, lever, position)
                        df.loc[num, 'result',] = result
                        # df.loc['stP{}*stL{}*mH{}'.format(stopProfit, stopLoss, maxHoldBar),
                        # 'l{}*p{}'.format(lever, position)] = round(result, 3)
                        # df.loc['stpPrf{}'.format(stopProfit),'stpLos{}'.format(stopLoss)] = round(result, 3)
    print('\n{} to {}  bar{}'.format(startT, endT, bar))
    df = df.sort_values(by='result', ascending=False)
    df.reset_index(inplace=True, drop=True)
    print(df)


def defineT():
    startT = pd.to_datetime('2025-01-01 00:00:00')
    for i in range(7):
        endT = startT + relativedelta(months=1)
        # print(startT,endT)
        # analyse_oneSit_allSwap(startT, endT, '1h', 1.5,
        #                        0.5, 0.7, -0.1, 144)
        analyse_allSit_allSwap_someT(startT, endT, '1h')
        startT = endT


if __name__ == '__main__':
    # print(analyse_oneSit_oneSwap('HUMAUSDT', '1h', 1.5, 0.5,
    #                              0.7, -0.1, 144))
    analyse_oneSit_allSwap('2025-02-01', '2025-03-01', '1h', 1.5,
                           1, 0.5, -0.2, 192)
    # analyse_allSit_allSwap_someT('2025-06-01', '2025-07-01', '1h')
    # defineT()

'''
拟定参数：
'1h', 2, 1, 0.5, -0.1, 48
'''
