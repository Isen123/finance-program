import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta
import datetime

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)

"""
1.回测策略：本策略采用单eLOI较高+当日涨跌幅作为做多信号，可拓展为多空双向策略
2.回测维度：杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），杠杆倍数（lever），仓位比率（position）,
交易所（exchange），bar，longELSOI值，做多的当日涨跌幅限制（longR）
"""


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


def standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar):
    if eLSOIDf_dict:
        pass
    else:
        eLSOIDf_dict = {}
        for nameStr in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\eliteLSOIRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\eliteLSOIRatio\{}\{}'.format(exchange, bar, nameStr))

            # dfx['eLSOI'] = nameStr
            eLSOIDf_dict[nameStr] = dfx
    return eLSOIDf_dict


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


def analyse_oneSit_oneSwap(name, stopProfitR, stopLossR, lever, position, exchange,
                           bar, longELSOI, longR, swapDf_dict=None, eLSOIDf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备df'''
    try:
        # 获取合约eLSOI指标
        eLSOIDf_dict = standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar)
        df0_eLSOI = eLSOIDf_dict[name].copy()
        # 获取合约k线
        swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
        df0 = swapDf_dict[name].copy()
        # 去掉最后一天
        df0 = df0[:-1].copy()
        # print(df0)
        # print(df0_eLSOI)
        #合并
        df0 = pd.merge(df0, df0_eLSOI, how='left', on='time')
        # 整理合并的df
        del df0['longR'], df0['shortR'], df0['swap']
    except:
        df0 = pd.DataFrame()
    if len(df0) > 3:
        '''p2-买点算法'''
        df0['changeR'] = df0['close'] / df0['close'].shift(1)
        df0.loc[0, 'changeR'] = df0.loc[0, 'close'] / df0.loc[0, 'open']
        df0['sig'] = 'nan'
        for index, row in df0.iterrows():
            if row['eLSOI'] > longELSOI and row['changeR'] < longR:
                df0.loc[index + 1, 'sig'] = 'long'
        df0 = df0[:-1].copy()
        '''p3-卖点算法，收益率计算'''
        df_result = pd.DataFrame()
        result_index = -1
        for index, row in df0.iterrows():
            if row['sig'] == 'long':
                result_index += 1
                direction = 'long'
                df_result.loc[result_index, 'name'] = name
                df_result.loc[result_index, 'staT'] = df0.loc[index, 'time']
                df_result.loc[result_index, 'staP'] = staP = df0.loc[index - 1, 'close']
                df_result.loc[result_index, 'endP'] = endP = df0.loc[index, 'close']
                df_result.loc[result_index, 'maxP'] = maxP = df0.loc[index, 'high']
                df_result.loc[result_index, 'minP'] = minP = df0.loc[index, 'low']
                maxLossLvR, maxPrftLvR, maxLossLvPsR, maxPrftLvPsR, endGetLvPsR = standard_getR_calculate(
                    lever, position, stopProfitR, stopLossR, direction, staP, endP, maxP, minP)
                df_result.loc[result_index, 'mLL'] = maxLossLvR
                df_result.loc[result_index, 'mPL'] = maxPrftLvR
                df_result.loc[result_index, 'mLLP'] = maxLossLvPsR
                df_result.loc[result_index, 'mPLP'] = maxPrftLvPsR
                df_result.loc[result_index, 'get'] = endGetLvPsR

    else:
        df_result = pd.DataFrame()
    # print(df0)
    # print(df_result)
    return df_result


def analyse_oneSit_allSwap(startT, endT, stopProfitR, stopLossR, lever, position, exchange,
                           bar, longELSOI, longR, swapDf_dict=None, eLSOIDf_dict=None):
    """本策略先计算全时间范围下定因子全合约收益"""
    # 获取合约eLSOI指标
    eLSOIDf_dict = standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar)
    # 获取合约k线
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    if os.path.exists(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI1'
                      r'_oneSit_allSwap_data\{}\{}\stP{}_stL{}_l{}_p{}_longELS{}_longR{}'
                              .format(exchange, bar, stopProfitR, stopLossR, lever, position, longELSOI, longR)):
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI1'
                         r'_oneSit_allSwap_data\{}\{}\stP{}_stL{}_l{}_p{}_longELS{}_longR{}'
                         .format(exchange, bar, stopProfitR, stopLossR, lever, position, longELSOI, longR))
    else:
        goalT_swap_list = []
        for dfs in swapDf_dict.values():
            goalT_swap_list.append(dfs.iloc[0]['swap'])
        # print(goalT_swap_list)
        # 构造df
        df = pd.DataFrame()
        for name in goalT_swap_list:
            df1 = analyse_oneSit_oneSwap(name, stopProfitR, stopLossR, lever, position, exchange,
                                         bar, longELSOI, longR, swapDf_dict, eLSOIDf_dict)
            df = pd.concat([df, df1], ignore_index=True)
        df = df.sort_values(by='staT', ascending=True)
        df.reset_index(inplace=True, drop=True)
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI1'
               r'_oneSit_allSwap_data\{}\{}'.format(exchange, bar))
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\stP{}_stL{}_l{}_p{}_longELS{}_longR{}'.format(
            way, stopProfitR, stopLossR, lever, position, longELSOI, longR),
            index=False, encoding='utf-8-sig')
    # print(df)
    # 裁剪限定时间内片段
    df['staT'] = pd.to_datetime(df['staT'])
    startT = pd.to_datetime(startT)
    endT = pd.to_datetime(endT)
    df = df[df['staT'] <= endT]
    df = df[df['staT'] >= startT]
    df['cumG'] = df['get'].cumprod()
    print(df)
    try:
        result = round(df.iloc[-1]['cumG'], 3)
    except:
        result = 1
    # print(result)
    return result


def analyse_allSit_allSwap_someT(startT, endT, exchange, bar, swapDf_dict=None, eLSOIDf_dict=None):
    """本函数基于上级函数计算并储存的data，更新日期后可删除data再次计算"""
    # 获取合约eLSOI指标
    eLSOIDf_dict = standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar)
    # 获取合约k线
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df = pd.DataFrame()
    '''
    范例：
    
    '''
    longELSOI_LS = [1.35, 1.4, 1.45, 1.5]
    longR_LS = [0.8, 0.85, 0.9, 0.95]
    stopProfitR_LS = [1.1, 1.2, 1.3, 1.5, 100]
    stopLossR_LS = [0]
    lever_LS = [2, 4, 6, 8]
    position_LS = [0.1, 0.3, 0.5]
    calculateNum = (len(longELSOI_LS) * len(longR_LS) * len(stopProfitR_LS) * len(stopLossR_LS)
                    * len(lever_LS) * len(position_LS))
    num = 0
    for longELSOI in longELSOI_LS:
        for longR in longR_LS:
            for stopProfitR in stopProfitR_LS:
                for stopLossR in stopLossR_LS:
                    for lever in lever_LS:
                        for position in position_LS:
                            num += 1
                            nowT = str(datetime.datetime.now())[11:]
                            print('{}/{} {}~{} longELSOI{} longR{} stopProfitR{} stopLossR{} lever{} position{} T{}'
                                  .format(num, calculateNum, startT, endT, longELSOI, longR, stopProfitR,
                                          stopLossR, lever, position, nowT), end=' ')
                            result = analyse_oneSit_allSwap(startT, endT, stopProfitR, stopLossR, lever, position,
                                                            exchange, bar, longELSOI, longR)
                            print('result={}'.format(result))
                            df.loc[num, 'lELS'] = longELSOI
                            df.loc[num, 'lR'] = longR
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
    startT = pd.to_datetime('2024-04-01 00:00:00')
    for i in range(8):
        endT = startT + relativedelta(months=3)
        # print(startT, endT)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT, exchange, '1d')
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_stra'
               r'tegy\eLSOI\analyse\eLSOI1_defineT_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        '''月份+'''
        startT = endT


if __name__ == '__main__':
    # analyse_oneSit_oneSwap('AZTEC-USDT-SWAP', 3, 0, 2, 0.5, 'okx',
    #                        '1d', 1.4, 0.9)
    analyse_oneSit_allSwap('2024-01-01', '2025-01-01', 3, 0, 2,
                           0.5, 'okx', '1d', 1.4, 0.9)
    # analyse_allSit_allSwap_someT('2026-01-01', '2027-01-01', 'okx', '1d')
    # defineT('okx')