import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

'''
1.回测策略：连续n个bar同色则建仓，一个方向仅新合约第一次触发有效
2.回测维度：连续n个bar的n（continueBN）和bar，卖出时机含杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），
最长持仓时间（maxHoldBN），杠杆倍数（lever），仓位比率（position），最大有效bar数（maxValidBN），
交易所（exchange），交易方向（direction）
3.简称标准：BarNumber=BN
4.计算标准：所有比率以1为盈亏分界点，所有时间以1bar为衡量标准
5.策略特定名词解释：direction三个方向为long,short,both
'''


def standard_get_swapDf_dict_list(swapDf_dict, exchange, bar):
    if swapDf_dict:
        pass
    else:
        swapDf_dict = {}
        for nameStr in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                                  r'tabase\data\btc_{}\swap\all_swap\{}'.format(exchange, bar)):
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, nameStr))
            dfx['swap'] = nameStr
            swapDf_dict[nameStr] = dfx
    return swapDf_dict


def standard_getR_calculate(lever, position, stopProfitR, stopLossR, shortLong,
                            startP, endP, maxP, minP):
    """本函数通过传入《杠杆，仓位，止盈率，止损率，多空方向，起止价格，最高最低价格》计算出收益率(全仓算法)"""
    # print(lever, position, stopProfitR, stopLossR, shortLong, startP, endP, maxP, minP)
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


def analyse_oneSit_oneSwap(name, continueBN, maxHoldBN, lever, position, exchange, bar='4h',
                           stopProfitR=10, stopLossR=0, maxValidBN=10000, direction='both', swapDf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    '''p1-准备df'''
    #读取k线df
    df0 = swapDf_dict[name]
    df0['time'] = pd.to_datetime(df0['time'])
    # 读取资金费df(略)
    # 融合k线df和资金费df（略）
    #排除第一根bar（略）
    '''p2-买点算法（continueBN）'''
    df0['changeR'] = (df0['close'] - df0['open']) / df0['open'] + 1
    upNum = 0
    fallNum = 0
    #筛选连续n个bar
    for index, row in df0.iterrows():
        if row['changeR'] > 1:
            upNum += 1
            fallNum = 0
        else:
            upNum = 0
            fallNum += 1
        df0.loc[index, 'upNum'] = upNum
        df0.loc[index, 'fallNum'] = fallNum
    #根据n个bar计算买入点
    shortIndex = longIndex = None
    # print(df0)
    for index, row in df0.iterrows():
        if row['upNum'] == continueBN:
            longIndex = int(index)
            break
    for index, row in df0.iterrows():
        if row['fallNum'] == continueBN:
            shortIndex = int(index)
            break

    '''p3-卖点算法，收益率计算（maxHoldBN, lever, position，bar，stopProfitR，stopLossR，maxValidBN）'''
    if shortIndex != None and shortIndex < maxValidBN and (shortIndex + maxHoldBN) < len(df0) - 1:
        shortT = df0.iloc[shortIndex + 1]['time']
        shortP = df0.iloc[shortIndex]['close']
        shortEndIndex = shortIndex + maxHoldBN
        df_short = df0.iloc[shortIndex + 1:shortEndIndex + 1].copy()
        shortEndP = df_short.iloc[-1]['close']
        shortMaxP = df_short['high'].max()
        shortMinP = df_short['low'].min()
        shortMaxLossLvR, shortMaxPrftLvR, shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet = (
            standard_getR_calculate(lever, position, stopProfitR, stopLossR, 'short',
                                    shortP, shortEndP, shortMaxP, shortMinP))
        # 添加重要参数形成df
        shortEndT = df0.iloc[shortEndIndex + 1]['time']
        # print(shortT, shortEndT)
    else:
        shortT = shortEndT = df0.iloc[-1]['time']
        shortP = shortEndP = shortMaxLossLvR = shortMaxPrftLvR = shortMaxLossLvPsR = \
            shortMaxPrftLvPsR = shortGet = 1
    df_return = pd.DataFrame(
        [[name, shortT, shortEndT, shortP, shortEndP, shortMaxLossLvR, shortMaxPrftLvR,
          shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet]],
        columns=['name', 'shtT', 'shtET', 'shtP', 'shtEP', 'maxLL', 'maxLP', 'maxLPL', 'maxLPP', 'get'])
    # print(df_return)
    return df_return


def analyse_oneSit_allSwap(startT, endT, continueBN, maxHoldBN, lever, position, exchange, bar='4h',
                           stopProfitR=10, stopLossR=0, maxValidBN=10000, direction='both', swapDf_dict=None):
    """本函数分析固定参数下全合约真实收益情况，包含考虑同时持仓的情况"""
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    # 筛选合格时间
    startT = pd.to_datetime(startT)  # 字符串转时间格式
    endT = pd.to_datetime(endT)
    goalT_swap_list = []
    for dfs in swapDf_dict.values():
        swapStartT = dfs.iloc[0]['time']
        swapStartT = pd.to_datetime(swapStartT)
        # print(swapStartT)
        if startT <= swapStartT < endT:
            goalT_swap_list.append(dfs.iloc[0]['swap'])
    # print(goalT_swap_list)
    # 构造df
    df = pd.DataFrame()
    for name in goalT_swap_list:
        df1 = analyse_oneSit_oneSwap(name, continueBN, maxHoldBN, lever, position, exchange, bar,
                                     stopProfitR, stopLossR, maxValidBN, direction, swapDf_dict)
        # print(df1)
        df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='shtT', ascending=True)
    df.reset_index(inplace=True, drop=True)
    df['cumG'] = df['get'].cumprod()
    # print(df)
    df.dropna(inplace=True)
    result = df.iloc[-1]['cumG']
    # print('{} to {} continueBN{} maxHoldBN{} l{} p{} = {}'.format(
    #     startT, endT, continueBN, maxHoldBN, lever, position, result))
    return result


def analyse_allSit_allSwap_someT(startT, endT, exchange, bar='4h', swapDf_dict=None):
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df = pd.DataFrame()
    '''
    continueBN_LS = [2, 3, 4]
    maxHoldBN_LS = [1, 3, 5, 7, 10, 15, 20, 25]
    lever_LS = [5, 7, 9, 12, 15, 20]
    position_LS = [0.2, 0.3, 0.5]  #1//pos=容纳持仓量
    stopProfitR_LS = [1.5, 2.0, 2.5, 3, 3.5, 100]
    stopLossR_LS = [0, 0.5, 0.8]
    '''
    continueBN_LS = [2, 3, 4]
    maxHoldBN_LS = [1, 3, 5, 7, 10, 15, 20, 25]
    lever_LS = [5, 7, 9, 12, 15, 20]
    position_LS = [0.2, 0.3, 0.5]  # 1//pos=容纳持仓量
    stopProfitR_LS = [1.5, 2.0, 2.5, 3, 3.5, 100]
    stopLossR_LS = [0, 0.5, 0.8]
    calculateNum = (len(continueBN_LS) * len(maxHoldBN_LS) * len(lever_LS) * len(position_LS)
                    * len(stopProfitR_LS) * len(stopLossR_LS))
    num = 0
    for continueBN in continueBN_LS:
        for maxHoldBN in maxHoldBN_LS:
            for lever in lever_LS:
                for position in position_LS:
                    for stopProfitR in stopProfitR_LS:
                        for stopLossR in stopLossR_LS:
                            num += 1
                            result = analyse_oneSit_allSwap(
                                startT, endT, continueBN, maxHoldBN, lever, position,
                                exchange, bar='4h', stopProfitR=stopProfitR, stopLossR=stopLossR,
                                maxValidBN=10000, direction='both', swapDf_dict=swapDf_dict)
                            # print('{}/{} {}**{} continueBN{} maxHoldBN{} stopProfitR{} l{} p{} = {}'.format(
                            #     num, calculateNum, startT, endT, continueBN, maxHoldBN,
                            #     stopProfitR, lever, position, result))
                            df.loc[num, 'ctnBN'] = continueBN
                            df.loc[num, 'mHdBN'] = maxHoldBN
                            df.loc[num, 'stpPfR'] = stopProfitR
                            df.loc[num, 'stpLsR'] = stopLossR
                            df.loc[num, 'lev'] = lever
                            df.loc[num, 'pos'] = position
                            df.loc[num, 'result'] = result
    # print('\n{} to {}  bar{}'.format(startT, endT, bar))
    df = df.sort_values(by='result', ascending=False)
    df.reset_index(inplace=True, drop=True)
    print(df)
    return df


def defineT(exchange):
    startT = pd.to_datetime('2025-01-01 00:00:00')
    for i in range(9):
        endT = startT + relativedelta(months=3)
        print(startT, endT)
        '''单参测试'''
        # analyse_oneSit_allSwap(startT, endT, 3, 20,
        #                        9, 0.5, exchange)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT, exchange)
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_new_c'
               r'oin\analyse\SNC4_analyse_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        '''月份+'''
        startT = endT


if __name__ == '__main__':
    # print(analyse_oneSit_oneSwap('WLFI-USDT-SWAP', 3, 15,
    #                              9, 0.5, 'okex', stopProfitR=3))
    # analyse_oneSit_allSwap('2025-09-01', '2025-10-01', 3, 15,
    #                        9, 0.5, 'okex', stopProfitR=3, stopLossR=0)
    # analyse_allSit_allSwap_someT('2025-09-01', '2025-10-01', 'okex')
    defineT('bnc')
