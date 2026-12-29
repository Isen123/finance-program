import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta
import datetime

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50000)

'''
1.回测策略：3日涨幅（或相对最低价）50%，且净上影线20%，则做空
2.回测维度：杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），杠杆倍数（lever），仓位比率（position）,交易所（exchange），
bar，涨幅计算日（nDay），n日涨幅（nRate）,净影系数（netShadow）
3.计算标准：所有比率以1为盈亏分界点，所有时间以1bar为衡量标准
4.注意事项：本篇中startT，endT约束的是合约上市日期
'''


def standard_get_swapDf_dict_list(swapDf_dict, exchange, bar):
    if swapDf_dict:
        pass
    else:
        swapDf_dict = {}
        for nameStr in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                                  r'tabase\data\btc_{}\swap\all_swap\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, nameStr))

            dfx['swap'] = nameStr
            swapDf_dict[nameStr] = dfx
    return swapDf_dict


def standard_getR_calculate(lever, position, stopProfitR, stopLossR, shortLong,
                            startP, endP, maxP, minP):
    """本函数通过传入《杠杆，仓位，止盈率，止损率，多空方向，起止价格，最高最低价格》计算出收益率(全仓算法)"""
    if shortLong == 'short':
        maxLossLvR = (1 - maxP / startP) * lever + 1  #计算带杠杆的最大损失
        maxPrftLvR = (1 - minP / startP) * lever + 1  # 计算带杠杆的最大盈利
        # print(maxPrftLvR, minP, startP)
        endGetLvR = (1 - endP / startP) * lever + 1  # 计算带杠杆的持仓至最后的收益
        if maxLossLvR < stopLossR:  #止损
            endGetLvPsR = (stopLossR - 1) * position + 1  #计算带杠杆+仓位的最大损失
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
        elif maxPrftLvR > stopProfitR:  #止盈
            endGetLvPsR = (stopProfitR - 1) * position + 1  # 计算带杠杆+仓位的最大损失
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
        else:  #持有至结束
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
            endGetLvPsR = (endGetLvR - 1) * position + 1
    else:
        pass
    return (round(maxLossLvR, 3), round(maxPrftLvR, 3),
            round(maxLossLvPsR, 3), round(maxPrftLvPsR, 3), round(endGetLvPsR, 3))


def calculate_nDayR(df0, nDay):
    """计算n日涨幅"""
    # n日内最低价的算法
    for i in range(nDay):
        df0['{}dayLow'.format(i + 1)] = df0['low'].shift(i)
        df0['{}dayOp'.format(i + 1)] = df0['open'].shift(i)
        df0['{}dayCl'.format(i + 1)] = df0['close'].shift(i)
    df0.dropna(inplace=True)
    for index, row in df0.iterrows():
        nDayMinLow_list = []
        nDatMinOpCl_list = []
        for i in range(nDay):
            nDayMinLow_list.append(row['{}dayLow'.format(i + 1)])
            nDatMinOpCl_list.append(row['{}dayOp'.format(i + 1)])
            nDatMinOpCl_list.append(row['{}dayCl'.format(i + 1)])
        nDayMinLow = min(nDayMinLow_list)
        nDatMinOpCl = min(nDatMinOpCl_list)
        df0.loc[index, '{}dayMinLow'.format(nDay)] = nDayMinLow
        df0.loc[index, '{}dayMinOpCl'.format(nDay)] = nDatMinOpCl

    for i in range(nDay):
        del df0['{}dayLow'.format(i + 1)], df0['{}dayOp'.format(i + 1)], df0['{}dayCl'.format(i + 1)]
    # n日收盘相对最低价涨幅
    df0['{}dayR1'.format(nDay)] = df0['close'] / df0['{}dayMinLow'.format(nDay)]
    df0['{}dayR2'.format(nDay)] = df0['close'] / df0['{}dayMinOpCl'.format(nDay)]
    return df0


def calculate_netShadow(df0):
    for index, row in df0.iterrows():
        ind1 = max(row['close'], row['open'])
        ind2 = min(row['close'], row['open'])
        highShadow = row['high'] / ind1
        df0.loc[index, 'highShadow'] = (highShadow - 1) * 100
        lowShadow = ind2 / row['low']
        df0.loc[index, 'lowShadow'] = (lowShadow - 1) * 100
    df0['netShad1'] = df0['lowShadow'] - df0['highShadow']

    return df0


def analyse_oneSit_oneSwap(name, nDay, nRate, netShadowA, netShadowB, stopProfitR, stopLossR, lever,
                           position, exchange, bar, swapDf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备df'''
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df00 = swapDf_dict[name].copy()
    # 去掉最后一天
    df0 = df00[:-1].copy()
    '''p2-买点算法'''
    df0['enter'] = 'nan'
    if len(df0) > nDay + 2:
        #计算每日涨跌幅
        df0['changeR'] = df0['close'] / df0['close'].shift(1)
        #计算n日涨幅
        df0 = calculate_nDayR(df0, nDay)
        #计算净影系数
        df0 = calculate_netShadow(df0)
        #根据n日涨幅和净影系数计算做空日期
        for index, row in df0.iterrows():
            if row['{}dayR1'.format(nDay)] > nRate:
                df0.loc[index, '{}dayRQua'.format(nDay)] = 'yes1'
            if row['{}dayR2'.format(nDay)] > nRate:
                df0.loc[index, '{}dayRQua'.format(nDay)] = 'yes2'
            if row['netShad1'] < -netShadowB * 100:
                df0.loc[index, 'netShdQua'] = 'yes2'
            if row['netShad1'] < -netShadowA * 100:
                df0.loc[index, 'netShdQua'] = 'yes1'
        #检查ndayRQua，netShdQua两列是否存在
        df0_colNameList = df0.columns.tolist()
        # print(df0_colNameList)
        #ndayRQua，netShdQua两列存在时计算进行short判定
        if '{}dayRQua'.format(nDay) in df0_colNameList and 'netShdQua' in df0_colNameList:
            for index, row in df0.iterrows():
                if row['netShdQua'.format(nDay)] == 'yes1':
                    if row['{}dayRQua'.format(nDay)] != 'nan':
                        df0.loc[index, 'enter'] = 'short'
                if row['netShdQua'.format(nDay)] == 'yes2':
                    if row['{}dayRQua'.format(nDay)] == 'yes2':
                        df0.loc[index, 'enter'] = 'short'
    #将最后一天改为不交易防止报错
    df0.reset_index(inplace=True, drop=True)
    df0.loc[len(df0) - 1, 'enter'] = 'nann'
    print(df0)
    '''p3-卖点算法，收益率计算'''
    df_result = pd.DataFrame()
    result_index = -1
    for index, row in df0.iterrows():
        if row['enter'] == 'short':
            result_index += 1
            df_result.loc[result_index, 'shtT'] = df0.loc[index + 1, 'time']
            df_result.loc[result_index, 'shtP'] = shortP = df0.loc[index, 'close']
            df_result.loc[result_index, 'shtEP'] = shortEndP = df0.loc[index + 1, 'close']
            df_result.loc[result_index, 'shtMaxP'] = shortMaxP = df0.loc[index + 1, 'high']
            df_result.loc[result_index, 'shtMinP'] = shortMinP = df0.loc[index + 1, 'low']
            shortMaxLossLvR, shortMaxPrftLvR, shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet = (
                standard_getR_calculate(lever, position, stopProfitR, stopLossR, 'short',
                                        shortP, shortEndP, shortMaxP, shortMinP))
            df_result.loc[result_index, 'mLos1'] = shortMaxLossLvR
            df_result.loc[result_index, 'mPrf1'] = shortMaxPrftLvR
            df_result.loc[result_index, 'mLos2'] = shortMaxLossLvPsR
            df_result.loc[result_index, 'mPrf2'] = shortMaxPrftLvPsR
            df_result.loc[result_index, 'get'] = shortGet
    df_result['name'] = name
    print(df_result)
    return df_result


def analyse_oneSit_allSwap(startT, endT, nDay, nRate, netShadowA, netShadowB, stopProfitR,
                           stopLossR, lever, position, exchange, bar, swapDf_dict=None):
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    if os.path.exists(
            r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short'
            r'_long_regression\analyse\SLR6_oneSit_allSwap_data\nD{}_nR{}_nSdA{}_nSdB{}_stP{}_stL{}_l{}_p{}'
                    .format(nDay, nRate, netShadowA, netShadowB, stopProfitR, stopLossR, lever, position)):
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short'
                         r'_long_regression\analyse\SLR6_oneSit_allSwap_data\nD{}_nR{}_nSdA{}_nSdB{}_stP{}_stL{}_l{}_p{}'
                         .format(nDay, nRate, netShadowA, netShadowB, stopProfitR, stopLossR, lever, position))
    else:
        goalT_swap_list = []
        for dfs in swapDf_dict.values():
            goalT_swap_list.append(dfs.iloc[0]['swap'])
        # print(goalT_swap_list)
        # 构造df
        df = pd.DataFrame()
        for name in goalT_swap_list:
            df1 = analyse_oneSit_oneSwap(name, nDay, nRate, netShadowA, netShadowB, stopProfitR, stopLossR, lever,
                                         position, exchange, bar, swapDf_dict)
            df = pd.concat([df, df1], ignore_index=True)
        df = df.sort_values(by='shtT', ascending=True)
        df.reset_index(inplace=True, drop=True)
        # df['cumG'] = df['get'].cumprod()
        # result = round(df.iloc[-1]['cumG'], 3)
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short'
               r'_long_regression\analyse\SLR6_oneSit_allSwap_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\nD{}_nR{}_nSdA{}_nSdB{}_stP{}_stL{}_l{}_p{}'
                  .format(way, nDay, nRate, netShadowA, netShadowB, stopProfitR, stopLossR, lever, position),
                  index=False, encoding='utf-8-sig')
    # print(df)
    #裁剪限定时间内片段
    df['shtT'] = pd.to_datetime(df['shtT'])
    startT = pd.to_datetime(startT)
    endT = pd.to_datetime(endT)
    df = df[df['shtT'] <= endT]
    df = df[df['shtT'] >= startT]
    df['cumG'] = df['get'].cumprod()
    print(df)
    try:
        result = round(df.iloc[-1]['cumG'], 3)
    except:
        result = 1
    # print(result)
    return result


def analyse_allSit_allSwap_someT(startT, endT, exchange, bar, swapDf_dict=None):
    """本函数基于上级函数计算并储存的data，更新日期后可删除data再次计算"""
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df = pd.DataFrame()
    '''
    范例：
    nDay_LS = [2, 3, 4, 5, 7]
    nRate_LS = [1.3, 1.5, 1.7, 2]
    netShadowA_LS = [0.1, 0.15, 0.2]
    netShadowB_LS = [0, 0.05]
    stopProfitR_LS = [100]
    stopLossR_LS = [0]
    lever_LS = [1, 2, 3, 5, 7, 9, 12]
    position_LS = [0.3, 0.5, 0.7]
    '''
    nDay_LS = [1, 2, 3, 4, 5]
    nRate_LS = [1.2, 1.3, 1.4, 1.5, 1.7, 2]
    netShadowA_LS = [0.1, 0.15, 0.2, 10000]
    netShadowB_LS = [0, 0.05, 0.1, 0.15, 0.2]
    stopProfitR_LS = [100]
    stopLossR_LS = [0]
    lever_LS = [1, 2, 3, 5]
    position_LS = [0.3, 0.5]
    calculateNum = (len(nDay_LS) * len(nRate_LS) * len(netShadowA_LS) * len(netShadowB_LS) * len(stopProfitR_LS) *
                    len(stopLossR_LS) * len(lever_LS) * len(position_LS))
    # print(calculateNum)
    num = 0
    for nDay in nDay_LS:
        for nRate in nRate_LS:
            for nShadowA in netShadowA_LS:
                for nShadowB in netShadowB_LS:
                    for stopProfitR in stopProfitR_LS:
                        for stopLossR in stopLossR_LS:
                            for lever in lever_LS:
                                for position in position_LS:
                                    num += 1
                                    nowT = str(datetime.datetime.now())[11:]
                                    print('{}/{} {}~{} nDay{} nRate{} nShadowA={} nShadowB={} lever{} position{} T{}'
                                          .format(num, calculateNum, startT, endT, nDay, nRate, nShadowA, nShadowB,
                                                  lever, position, nowT), end=' ')
                                    result = analyse_oneSit_allSwap(
                                        startT, endT, nDay, nRate, nShadowA, nShadowB, stopProfitR,
                                        stopLossR, lever, position, exchange, bar, swapDf_dict)
                                    print('result={}'.format(result))
                                    df.loc[num, 'nD'] = nDay
                                    df.loc[num, 'nR'] = nRate
                                    df.loc[num, 'nShd1'] = nShadowA
                                    df.loc[num, 'nShd2'] = nShadowB
                                    df.loc[num, 'stpPfR'] = stopProfitR
                                    df.loc[num, 'stpLsR'] = stopLossR
                                    df.loc[num, 'lev'] = lever
                                    df.loc[num, 'pos'] = position
                                    df.loc[num, 'result'] = result
    df = df.sort_values(by='result', ascending=False)
    df.reset_index(inplace=True, drop=True)
    print(df)
    return df


def defineT(exchange):
    startT = pd.to_datetime('2025-01-01 00:00:00')
    for i in range(4):
        endT = startT + relativedelta(months=3)
        # print(startT, endT)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT, exchange, '1d')
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strat'
               r'egy\short_long_regression\analyse\SLR6_defineT_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        '''月份+'''
        startT = endT


if __name__ == '__main__':
    analyse_oneSit_oneSwap('BEATUSDT', 3, 2, 0.15, 0.1,
                           100, 0, 1, 0.3, 'bnc', '1d')
    # analyse_oneSit_allSwap('2025-10-01', '2026-10-01',2, 1.7, 10000, 0.15,
    #                        100, 0, 2, 0.3, 'bnc', '1d')
    # analyse_allSit_allSwap_someT('2025-01-01', '2025-04-01', 'bnc', '1d')
    # defineT('bnc')
