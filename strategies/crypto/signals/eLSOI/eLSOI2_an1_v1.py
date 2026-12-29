import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta
import datetime
import warnings

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
warnings.simplefilter(action='ignore', category=FutureWarning)

"""
1.回测策略：eLOI连续nDay日增长且增长率大于nR后降低时做空，反之做多
2.回测维度：杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），杠杆倍数（lever），仓位比率（position）,
交易所（exchange），k线单位（bar），eLOI持续涨跌最低时长限制（nDay），持续涨跌的日均增长率限制（riseR,fallR）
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


def standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar):
    if eLSOIDf_dict:
        pass
    else:
        eLSOIDf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\eliteLSOIRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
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
                           bar, riseR, fallR, nDay, swapDf_dict=None, eLSOIDf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备df'''
    try:
        # 获取合约eLSOI指标
        eLSOIDf_dict = standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar)
        df0_eLSOI = eLSOIDf_dict[name].copy()
        # 获取合约k线
        swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
        df0 = swapDf_dict[name].copy()
        # 去掉收尾bar
        df0 = df0[1:-1].copy()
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
        df0['eChange'] = df0['eLSOI'] / df0['eLSOI'].shift(1)
        df0 = df0[1:].copy()
        df0.reset_index(inplace=True, drop=True)
        #计算连续上涨的天数
        for index, row in df0.iterrows():
            num = 0
            if row['eChange'] >= 1:
                while True:
                    num += 1
                    if index - num >= 0 and df0.loc[index - num, 'eChange'] >= 1:
                        pass
                    else:
                        break
            df0.loc[index, 'rise'] = num
        # 计算连续下跌的天数
        for index, row in df0.iterrows():
            num = 0
            if row['eChange'] <= 1:
                while True:
                    num += 1
                    if index - num >= 0 and df0.loc[index - num, 'eChange'] <= 1:
                        pass
                    else:
                        break
            df0.loc[index, 'fall'] = num
        #增长率计算
        df0['aveRise'] = df0['avefall'] = -100
        for index, row in df0.iterrows():
            if row['rise'] == 0 and index - nDay >= 0 and df0.loc[index - 1, 'rise'] >= nDay:
                eChange_list = list(df0[int(index - df0.loc[index - 1, 'rise']):int(index)]['eChange'])
                # print(eChange_list)
                df0.loc[index, 'aveRise'] = sum(eChange_list) / len(eChange_list) - 1
            if row['fall'] == 0 and index - nDay >= 0 and df0.loc[index - 1, 'fall'] >= nDay:
                eChange_list = list(df0[int(index - df0.loc[index - 1, 'fall']):int(index)]['eChange'])
                # print(eChange_list)
                df0.loc[index, 'avefall'] = 1 - sum(eChange_list) / len(eChange_list)
        # print(df0)
        # print(name)
        #入场信号
        df0['sig'] = 'nan'
        for index, row in df0.iterrows():
            if row['avefall'] > fallR:
                df0.loc[index, 'sig'] = 'long'
            if row['aveRise'] > riseR:
                df0.loc[index, 'sig'] = 'short'
        '''p3-卖点算法，收益率计算'''
        df_result = pd.DataFrame()
        df_result['00'] = 0
        result_index = -1
        for index, row in df0.iterrows():
            if (row['sig'] == 'long' or row['sig'] == 'short') and int(index) < len(df0) - 1:
                if row['sig'] == 'long':
                    direction = 'long'
                else:
                    direction = 'short'
                result_index += 1
                #固定添加
                df_result.loc[result_index, 'name'] = name
                df_result.loc[result_index, 'staT'] = df0.loc[index + 1, 'time']
                df_result.loc[result_index, 'staP'] = staP = df0.loc[index, 'close']
                df_result.loc[result_index, 'endP'] = endP = df0.loc[index + 1, 'close']
                df_result.loc[result_index, 'maxP'] = maxP = df0.loc[index + 1, 'high']
                df_result.loc[result_index, 'minP'] = minP = df0.loc[index + 1, 'low']
                df_result.loc[result_index, 'direct'] = direction
                #其他添加
                df_result.loc[result_index, 'ave'] = max(df0.loc[index, 'aveRise'], df0.loc[index, 'avefall'])
                #计算
                maxLossLvR, maxPrftLvR, maxLossLvPsR, maxPrftLvPsR, endGetLvPsR = standard_getR_calculate(
                    lever, position, stopProfitR, stopLossR, direction, staP, endP, maxP, minP)
                #计算结果添加
                df_result.loc[result_index, 'mLL'] = maxLossLvR
                df_result.loc[result_index, 'mPL'] = maxPrftLvR
                df_result.loc[result_index, 'mLLP'] = maxLossLvPsR
                df_result.loc[result_index, 'mPLP'] = maxPrftLvPsR
                df_result.loc[result_index, 'get'] = endGetLvPsR
    else:
        df_result = pd.DataFrame()
    print(df0)
    print(df_result)
    return df_result


def analyse_oneSit_allSwap(startT, endT, stopProfitR, stopLossR, lever, position, exchange,
                           bar, riseR, fallR, nDay, swapDf_dict=None, eLSOIDf_dict=None):
    """本策略先计算全时间范围下定因子全合约收益"""
    # 获取合约eLSOI指标
    eLSOIDf_dict = standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar)
    # 获取合约k线
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    if os.path.exists(r'D:\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI2'
                      r'_oneSit_allSwap_data\{}\{}\stP{}_stL{}_l{}_p{}_riseR{}_fallR{}_nDay{}'.format(
        exchange, bar, stopProfitR, stopLossR, lever, position, riseR, fallR, nDay)):
        df = pd.read_csv(r'D:\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI2'
                         r'_oneSit_allSwap_data\{}\{}\stP{}_stL{}_l{}_p{}_riseR{}_fallR{}_nDay{}'.format(
            exchange, bar, stopProfitR, stopLossR, lever, position, riseR, fallR, nDay))
    else:
        goalT_swap_list = []
        for dfs in swapDf_dict.values():
            goalT_swap_list.append(dfs.iloc[0]['swap'])
        # print(goalT_swap_list)
        # 构造df
        df = pd.DataFrame()
        for name in goalT_swap_list:
            df1 = analyse_oneSit_oneSwap(name, stopProfitR, stopLossR, lever, position, exchange,
                                         bar, riseR, fallR, nDay, swapDf_dict, eLSOIDf_dict)
            df = pd.concat([df, df1], ignore_index=True)
        # print(df)
        try:
            df = df.sort_values(by='staT', ascending=True)
            df.reset_index(inplace=True, drop=True)
        except:
            pass
        '''保存'''
        way = (r'D:\python\financial engineer\BTC\exchange_strategy\eLSOI\analyse\eLSOI2'
               r'_oneSit_allSwap_data\{}\{}'.format(exchange, bar))
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\stP{}_stL{}_l{}_p{}_riseR{}_fallR{}_nDay{}'.format(
            way, stopProfitR, stopLossR, lever, position, riseR, fallR, nDay),
            index=False, encoding='utf-8-sig')
    # print(df)
    # 裁剪限定时间内片段并计算时段内收益
    try:
        del df['maxP'], df['minP']
        #裁剪
        df['staT'] = pd.to_datetime(df['staT'])
        startT = pd.to_datetime(startT)
        endT = pd.to_datetime(endT)
        df = df[df['staT'] <= endT]
        df = df[df['staT'] >= startT]
        #计算（单日内为单利，隔日为复利）
        bar_list = []
        staT0 = 0
        for index, row in df.iterrows():
            if row['staT'] != staT0:
                staT0 = row['staT']
                bar_list.append(staT0)
                dfxx = df[df['staT'] == staT0]
                # print(dfxx)
                oneDG = sum(list(dfxx['get'])) / len(list(dfxx['get']))
                # print(oneDG)
                df.loc[index, 'oneDG'] = oneDG
            else:
                df.loc[index, 'oneDG'] = 1.0
        df['cumG'] = df['oneDG'].cumprod()
        # print(df)
        result = round(df.iloc[-1]['cumG'], 3)
    except:
        result = 1
    # print(df)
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
    riseR_LS = [0.1,0.15,0.2]
    fallR_LS = [0.1,0.15,0.2]
    nDay_LS=[3,4,5]
    stopProfitR_LS = [1.1, 1.2, 1.3, 1.5,2,3, 100]
    stopLossR_LS = [0]
    lever_LS = [2, 4, 6, 8]
    position_LS = [0.1, 0.3, 0.5]
    '''
    riseR_LS = [0.15, 0.2, 0.25]
    fallR_LS = [0.15, 0.2, 0.25]
    nDay_LS = [3, 4, 5]
    stopProfitR_LS = [2, 2.5, 3, 100]
    stopLossR_LS = [0, 0.5]
    lever_LS = [3, 5]
    position_LS = [0.3, 0.5]
    calculateNum = (len(riseR_LS) * len(fallR_LS) * len(nDay_LS) * len(stopProfitR_LS) * len(stopLossR_LS)
                    * len(lever_LS) * len(position_LS))
    num = 0
    for riseR in riseR_LS:
        for fallR in fallR_LS:
            for nDay in nDay_LS:
                for stopProfitR in stopProfitR_LS:
                    for stopLossR in stopLossR_LS:
                        for lever in lever_LS:
                            for position in position_LS:
                                num += 1
                                nowT = str(datetime.datetime.now())[11:]
                                print('{}/{} {}~{} riseR{} fallR{} nDay{} stopProfitR{} stopLossR{} lever{} '
                                      'position{} T{}'
                                      .format(num, calculateNum, startT, endT, riseR, fallR, nDay, stopProfitR,
                                              stopLossR, lever, position, nowT), end=' ')
                                result = analyse_oneSit_allSwap(
                                    startT, endT, stopProfitR, stopLossR, lever, position, exchange, bar,
                                    riseR, fallR, nDay, swapDf_dict, eLSOIDf_dict)
                                print('result={}'.format(result))
                                df.loc[num, 'fallR'] = fallR
                                df.loc[num, 'riseR'] = riseR
                                df.loc[num, 'nD'] = nDay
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
        print(startT, endT)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT, exchange, '1d')
        '''保存'''
        way = (r'D:\python\financial engineer\BTC\exchange_stra'
               r'tegy\eLSOI\analyse\eLSA2_defineT_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        '''月份+'''
        startT = endT


if __name__ == '__main__':
    analyse_oneSit_oneSwap('PEPE-USDT-SWAP', 1.4, 0, 2, 0.5,
                           'okx', '1d', 0.0,0.0, 3)
    # analyse_oneSit_allSwap('2026-01-01', '2026-06-01', 100, 0.5, 5,
    #                        0.5, 'bnc', '1d', 0.25, 0.15, 3)
    # analyse_allSit_allSwap_someT('2026-02-01', '2026-03-18', 'bnc', '1d')
    # defineT('okx')
