import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

"""
1.回测策略：本策略采用单eLSA反转作为进场信号
2.回测维度：有效的k线范围（klineLmt），交易额限制（amtLmt），杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），
杠杆倍数（lever），仓位比率（position）,交易所（exchange），bar，持有k线数（holdNum）
"""


def standard_get_swapDf_dict_list(swapDf_dict, exchange, bar):
    if swapDf_dict:
        pass
    else:
        swapDf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_da'
                                  r'tabase\data\btc_{}\swap\all_swap\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_da'
                              r'tabase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, nameStr))

            dfx['swap'] = nameStr
            swapDf_dict[nameStr] = dfx
    return swapDf_dict


def standard_get_eLSADf_dict_list(eLSADf_dict, exchange, bar):
    if eLSADf_dict:
        pass
    else:
        eLSADf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\eliteLSAccountRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\eliteLSAccountRatio\{}\{}'.format(exchange, bar, nameStr))
            # dfx['eLSA'] = nameStr
            eLSADf_dict[nameStr] = dfx
    return eLSADf_dict


def standard_getR_calculate(lever, position, stopProfitR, stopLossR, shortLong,
                            startP, endP, maxP, minP):
    """本函数通过传入《杠杆，仓位，止盈率，止损率，多空方向，起止价格，最高最低价格》计算出收益率(全仓算法)"""
    if shortLong == 'short':
        maxLossLvR = (1 - maxP / startP) * lever + 1  # 计算带杠杆的最大损失
        maxPrftLvR = (1 - minP / startP) * lever + 1  # 计算带杠杆的最大盈利
        endGetLvR = (1 - endP / startP) * lever + 1  # 计算带杠杆的持仓至最后的收益
        if maxLossLvR < stopLossR:  # 止损
            endGetLvPsR = (stopLossR - 1) * position + 1  # 计算带杠杆+仓位的最大损失
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
        elif maxPrftLvR > stopProfitR:  # 止盈
            endGetLvPsR = (stopProfitR - 1) * position + 1  # 计算带杠杆+仓位的最大盈利
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
        else:  # 持有至结束
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
            endGetLvPsR = (endGetLvR - 1) * position + 1
    if shortLong == 'long':
        maxLossLvR = (minP / startP - 1) * lever + 1
        maxPrftLvR = (maxP / startP - 1) * lever + 1
        endGetLvR = (endP / startP - 1) * lever + 1
        if maxLossLvR < stopLossR:  # 止损
            endGetLvPsR = (stopLossR - 1) * position + 1
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
        elif maxPrftLvR > stopProfitR:  # 止盈
            endGetLvPsR = (stopProfitR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
        else:  # 持有至结束
            endGetLvPsR = (endGetLvR - 1) * position + 1
            maxLossLvPsR = (maxLossLvR - 1) * position + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * position + 1
    # print(maxLossLvR, maxPrftLvR, endGetLvR)
    # print(endGetLvPsR,maxLossLvPsR,maxPrftLvPsR)
    return (round(maxLossLvR, 3), round(maxPrftLvR, 3),
            round(maxLossLvPsR, 3), round(maxPrftLvPsR, 3), round(endGetLvPsR, 3))


def analyse_oneSit_oneSwap(name, klineLmt, stopProfitR, stopLossR, lever, position, exchange,
                           bar, holdNum, swapDf_dict=None, eLSADf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备df'''
    try:
        # 获取合约eLSA指标
        eLSADf_dict = standard_get_eLSADf_dict_list(eLSADf_dict, exchange, bar)
        df0_eLSA = eLSADf_dict[name].copy()
        #获取合约k线
        swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
        df00 = swapDf_dict[name].copy()
        # 去掉最后一天
        df0 = df00[:-1].copy()
        # print(df0)
        # print(df0_eLSA)
        # 合并df
        df0 = pd.merge(df0, df0_eLSA, how='left', on='time')
        # 整理合并的df
        del df0['eLSA'], df0['longR'], df0['shortR']
        # print(df0)
    except:
        df0 = pd.DataFrame()
    '''p2-买点算法'''
    shortIndex = None
    if len(df0) > 3:
        df0['changeR'] = df0['close'] / df0['close'].shift(1)
        df0.loc[0, 'changeR'] = df0.loc[0, 'close'] / df0.loc[0, 'open']
        #eLSAIndex_list在只判断第一个反转时只取第一个因子
        eLSAshortIndex_list = []
        eLSAlongIndex_list = []
        # print(df0)
        #判断eLSA是否变化
        for index, row in df0.iterrows():
            try:
                if df0.iloc[int(index)]['LSR'] > 1 and df0.iloc[int(index + 1)]['LSR'] < 1:
                    eLSAshortIndex_list.append(index)
            except:
                pass
            try:
                if df0.iloc[int(index)]['LSR'] < 1 and df0.iloc[int(index + 1)]['LSR'] > 1:
                    eLSAlongIndex_list.append(index)
            except:
                pass
        # print(eLSAshortIndex_list, eLSAlongIndex_list)
        #判断最先发生指标在做多还是做空集里
        if min(eLSAshortIndex_list) > min(eLSAlongIndex_list):
            eLSA_index = eLSAlongIndex_list[0]
            direction = 'long'
        else:
            eLSA_index = eLSAshortIndex_list[0]
            direction = 'short'

        #判断指标是否发生在限定时间内
        if eLSA_index >klineLmt:
            eLSA_index=None
    else:
        eLSA_index=direction=None
    # print(eLSA_index, direction)
    '''p3-卖点算法，收益率计算'''
    if eLSA_index != None:
        df_hold_part = df0[eLSA_index+1:eLSA_index+holdNum+2]
        # print(df_hold_part)
        startP=df_hold_part.iloc[0]['close']
        endP=df_hold_part.iloc[-1]['close']
        maxP=df_hold_part['high'].max()
        minP=df_hold_part['low'].min()
        # print(startP, endP, maxP, minP)
        MaxLossLvR, MaxPrftLvR, MaxLossLvPsR, MaxPrftLvPsR, get = (standard_getR_calculate(
            lever, position, stopProfitR, stopLossR, direction, startP, endP, maxP, minP))
        # print(MaxLossLvR, MaxPrftLvR, MaxLossLvPsR, MaxPrftLvPsR, get)
        # 其他重要参数
        startT = df_hold_part.iloc[1]['time']
        # print(startT)
    else:
        startT = df00.iloc[0]['time']
        startP= endP= maxP= minP=1
        MaxLossLvR= MaxPrftLvR= MaxLossLvPsR= MaxPrftLvPsR=get=1
    df_return = pd.DataFrame(
        [[name, startT, startP, endP, MaxLossLvR, MaxPrftLvR,
          MaxLossLvPsR, MaxPrftLvPsR,direction, get]],
        columns=['name', 'staT', 'staP', 'endP', 'mLos1', 'mPrf1', 'mLos2', 'mPrf2','direction', 'get'])
    print(df_return)
    return df_return

def analyse_oneSit_allSwap(startT, endT,klineLmt, stopProfitR, stopLossR, lever, position,
                                 exchange, bar, holdNum, swapDf_dict=None, eLSADf_dict=None):
    """本函数分析固定参数下全合约真实收益情况，包含考虑同时持仓的情况"""
    # 获取合约eLSA指标
    eLSADf_dict = standard_get_eLSADf_dict_list(eLSADf_dict, exchange, bar)
    # 获取合约k线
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
    print(goalT_swap_list)
    # 构造df
    df = pd.DataFrame()
    for name in goalT_swap_list:
        df1 = analyse_oneSit_oneSwap(name, klineLmt, stopProfitR, stopLossR, lever, position, exchange,
                           bar, holdNum, swapDf_dict, eLSADf_dict)
        # print(df1)
        df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='staT', ascending=True)
    df.reset_index(inplace=True, drop=True)
    df['cumG'] = df['get'].cumprod()
    print(df)
    df.dropna(inplace=True)
    result = df.iloc[-1]['cumG']
    return result


if __name__ == '__main__':
    # analyse_oneSit_oneSwap('ESP-USDT-SWAP', 5, 10, 0, 2,
    #                        0.5, 'okx', '1d', 5)
    analyse_oneSit_allSwap('2025-09-01', '2026-10-01',5, 10, 0, 2,
                           0.5, 'okx', '1d', 5)