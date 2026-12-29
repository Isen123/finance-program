import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
1.回测策略：一红则空
2.回测维度：有效一红的时间范围（redLmt），交易额限制（amtLmt），杠杆后止盈率（stopProfitR），杠杆后止损率（stopLossR），
杠杆倍数（lever），仓位比率（position）,交易所（exchange），bar
3.简称标准：BarNumber=BN
4.计算标准：所有比率以1为盈亏分界点，所有时间以1bar为衡量标准
5.策略特定名词解释：direction三个方向为long,short,both
6.注意事项：仅交易1天的跳过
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


def analyse_oneSit_oneSwap(name, redLmt, amtLmt, stopProfitR, stopLossR, lever, position, exchange,
                           bar, swapDf_dict=None):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备df'''
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df00 = swapDf_dict[name].copy()
    # print(df00)
    #去掉最后一天
    df0 = df00[:-1].copy()
    # 读取资金费df(待写)
    # 融合k线df和资金费df（待写）
    '''p2-买点算法'''
    shortIndex = None
    if len(df0) > 3:
        df0['changeR'] = df0['close'] / df0['close'].shift(1)
        df0.loc[0, 'changeR'] = df0.loc[0, 'close'] / df0.loc[0, 'open']
        oneRedIndex = YOUR_ID
        #判断是否出现1红
        for index, row in df0.iterrows():
            if row['changeR'] > 1:
                oneRedIndex = index
                break
        #判断1红是否在限定时间内
        if oneRedIndex < redLmt:
            shortIndex = oneRedIndex
            # 判断成交量是否合格
            amt = df0.iloc[shortIndex]['amount']
            if amtLmt * 10000 > amt:
                shortIndex = None
    # print(shortIndex)
    '''p3-卖点算法，收益率计算'''
    if shortIndex != None:
        shortP = df0.iloc[shortIndex]['close']
        shortMaxP = df0.iloc[shortIndex + 1]['high']
        shortMinP = df0.iloc[shortIndex + 1]['low']
        shortEndP = df0.iloc[shortIndex + 1]['close']
        shortMaxLossLvR, shortMaxPrftLvR, shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet = (
            standard_getR_calculate(lever, position, stopProfitR, stopLossR, 'short',
                                    shortP, shortEndP, shortMaxP, shortMinP))
        # print(shortMaxLossLvR, shortMaxPrftLvR, shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet)
        # 其他重要参数
        shortT = df0.iloc[shortIndex + 1]['time']
        # print(shortT)
    else:
        shortT = df00.iloc[0]['time']
        shortP = shortMaxP = shortMinP = shortEndP = 1
        shortMaxLossLvR = shortMaxPrftLvR = shortMaxLossLvPsR = shortMaxPrftLvPsR = shortGet = 1
    df_return = pd.DataFrame(
        [[name, shortT, shortP, shortEndP, shortMaxLossLvR, shortMaxPrftLvR,
          shortMaxLossLvPsR, shortMaxPrftLvPsR, shortGet]],
        columns=['name', 'shtT', 'shtP', 'shtEP', 'mLos1', 'mPrf1', 'mLos2', 'mPrf2', 'get'])
    # print(df0)
    # print(df_return)
    return df_return


def analyse_oneSit_allSwap_someT(startT, endT, redLmt, amtLmt, stopProfitR, stopLossR, lever, position, exchange,
                                 bar, swapDf_dict=None):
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
        df1 = analyse_oneSit_oneSwap(name, redLmt, amtLmt, stopProfitR, stopLossR, lever, position, exchange,
                                     bar, swapDf_dict)
        df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='shtT', ascending=True)
    df.reset_index(inplace=True, drop=True)
    df['cumG'] = df['get'].cumprod()
    # print(df)
    result = round(df.iloc[-1]['cumG'], 3)
    # print(result)
    return result


def analyse_allSit_allSwap_someT(startT, endT, exchange, bar, swapDf_dict=None):
    swapDf_dict = standard_get_swapDf_dict_list(swapDf_dict, exchange, bar)
    df = pd.DataFrame()
    amtLmt_LS = [100]
    stopProfitR_LS = [100]
    stopLossR_LS = [0]
    redLmt_LS = [3, 4, 5, 7, 10, 20, 30]
    lever_LS = [1, 2, 3, 4, 5, 7, 9]
    position_LS = [0.2, 0.3, 0.5, 0.7]  # 1//pos=容纳持仓量
    calculateNum = (len(redLmt_LS) * len(amtLmt_LS) * len(stopProfitR_LS) *
                    len(stopLossR_LS) * len(lever_LS) * len(position_LS))
    num = 0
    for amtLmt in amtLmt_LS:
        for stopProfitR in stopProfitR_LS:
            for stopLossR in stopLossR_LS:
                for redLmt in redLmt_LS:
                    for lever in lever_LS:
                        for position in position_LS:
                            num += 1
                            result = analyse_oneSit_allSwap_someT(
                                startT, endT, redLmt, amtLmt, stopProfitR, stopLossR, lever,
                                position, exchange, bar, swapDf_dict)
                            print('{}/{} {}**{} redLmt{} lever{} position{}'.format(
                                num, calculateNum, startT, endT,redLmt, lever, position, result))
                            df.loc[num, 'amtLmt'] = amtLmt
                            df.loc[num, 'stpPfR'] = stopProfitR
                            df.loc[num, 'stpLsR'] = stopLossR
                            df.loc[num, 'redLmt'] = redLmt
                            df.loc[num, 'lev'] = lever
                            df.loc[num, 'pos'] = position
                            df.loc[num, 'result'] = result
    df = df.sort_values(by='result', ascending=False)
    df.reset_index(inplace=True, drop=True)
    print(df)
    return df


def defineT(exchange):
    startT = pd.to_datetime('2024-01-01 00:00:00')
    for i in range(8):
        endT = startT + relativedelta(months=3)
        print(startT, endT)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT, exchange, '1d')
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_new_c'
               r'oin\analyse\SNC5_analyse_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        '''月份+'''
        startT = endT


if __name__ == '__main__':
    analyse_oneSit_oneSwap('LIGHT-USDT-SWAP', 3, 10, 10, 0, 2,
                           0.5, 'okx', '1d')
    analyse_oneSit_allSwap_someT('2025-10-01', '2026-01-01', 4, 100, 100,
                                 0, 2, 0.3, 'bnc', '1d')
    # analyse_allSit_allSwap_someT('2025-12-01', '2025-12-29','bnc','1d')
    # defineT('okx')
