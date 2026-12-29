import os
import pandas as pd
import numpy as np
import urllib3
import requests
import time
import math
import statistics
import json
import datetime
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50000)

"""
1.回测策略：eLSA连续nD低于则做空
2.一级回测维度：eLSA连续n日数（nD）,elSA做空值（eLSAS），杠杆后止盈率（stpPrR），
杠杆后止损率（stpLsR），杠杆倍数（lv），仓位比率（pos）,交易所（exchange）,bar
3.二级回测维度：最低交易额（amtLmt）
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


def standard_get_LSADf_dict_list(LSADf_dict, exchange, bar):
    if LSADf_dict:
        pass
    else:
        LSADf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\LSAccountRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\LSAccountRatio\{}\{}'.format(exchange, bar, nameStr))
            # dfx['LSA'] = nameStr
            LSADf_dict[nameStr] = dfx
    return LSADf_dict


def standard_getR_calculate(lv, pos, stpPrR, stpLsR, shortLong,
                            startP, endP, maxP, minP):
    """本函数通过传入《杠杆，仓位，止盈率，止损率，多空方向，起止价格，最高最低价格》计算出收益率(全仓算法)"""
    if shortLong == 'short':
        maxLossLvR = (1 - maxP / startP) * lv + 1  # 计算带杠杆的最大损失
        maxPrftLvR = (1 - minP / startP) * lv + 1  # 计算带杠杆的最大盈利
        endGetLvR = (1 - endP / startP) * lv + 1  # 计算带杠杆的持仓至最后的收益
        if maxLossLvR < stpLsR:  # 止损
            endGetLvPsR = (stpLsR - 1) * pos + 1  # 计算带杠杆+仓位的最大损失
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
        elif maxPrftLvR > stpPrR:  # 止盈
            endGetLvPsR = (stpPrR - 1) * pos + 1  # 计算带杠杆+仓位的最大盈利
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
        else:  # 持有至结束
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
            endGetLvPsR = (endGetLvR - 1) * pos + 1
    if shortLong == 'long':
        maxLossLvR = (minP / startP - 1) * lv + 1
        maxPrftLvR = (maxP / startP - 1) * lv + 1
        endGetLvR = (endP / startP - 1) * lv + 1
        if maxLossLvR < stpLsR:  # 止损
            endGetLvPsR = (stpLsR - 1) * pos + 1
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
        elif maxPrftLvR > stpPrR:  # 止盈
            endGetLvPsR = (stpPrR - 1) * pos + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
        else:  # 持有至结束
            endGetLvPsR = (endGetLvR - 1) * pos + 1
            maxLossLvPsR = (maxLossLvR - 1) * pos + 1
            maxPrftLvPsR = (maxPrftLvR - 1) * pos + 1
    # print(maxLossLvR, maxPrftLvR, endGetLvR)
    # print(endGetLvPsR,maxLossLvPsR,maxPrftLvPsR)
    return (round(maxLossLvR, 3), round(maxPrftLvR, 3),
            round(maxLossLvPsR, 3), round(maxPrftLvPsR, 3), round(endGetLvPsR, 3))


def standard_filter_okxETFandCORP():
    while True:
        try:
            url = r'https://www.okx.com/priapi/v5/public/simpleProduct?instType=SWAP&includeType=1'
            headers = {
                'Authorization':
                    os.getenv("API_AUTHORIZATION", "")

            }
            data = requests.get(url, headers=headers, verify=False).json()
            # print(data)
            data = data['data']
            df = pd.DataFrame(data)
            # 上市公司和etf过滤器（区分大小写关键词：Inc,Corp,ETF）
            filter_list = []
            for index, row in df.iterrows():
                if ('Inc' in row['coinName'] or 'Corp' in row['coinName'] or 'Ltd' in row['coinName']
                        or 'ETF' in row['coinName'] or '(' in row['coinName'] or '2X' in row['coinName']
                        or '3X' in row['coinName'] or '2x' in row['coinName'] or '3x' in row['coinName']
                        or 'Index' in row['coinName'] or 'Shares' in row['coinName'] or 'Company' in row['coinName']
                        or 'LLC' in row['coinName'] or 'Limited' in row['coinName'] or 'Group' in row['coinName']
                        or 'PBC' in row['coinName'] or 'Oil' in row['coinName']):
                    df = df.drop(index)
                    filter_list.append(row['instId'])
            for index, row in df.iterrows():
                if 'Oil' in row['coinName']:
                    print(row['coinName'], row['instId'])
            # 整理顺序
            df = df.sort_values(by='listTime', ascending=True)
            df.reset_index(inplace=True, drop=True)
            # print(df)
            #固定添加
            for corp in ['AEHR', 'QQQ', 'JNJ', 'BSP', 'ZHIPU', 'QNT', 'ARM', 'NFLX']:
                filter_list.append(corp + '-USDT-SWAP')
            # print(filter_list)
            return filter_list
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry swap name................................')


def analyse_oneSit_oneSwap(name, stpPrR, stpLsR, lv, pos, nD, eLSAS,
                           eLSOIS, ELSASaELSOIS):
    """本函数分析单一情况下单个合约的表现"""
    '''p1-准备DataFrame——————————————————————————————————————————————————————————————————————————————'''
    # 获取合约k线
    df00 = swapDf_dict[name].copy()
    # print(df00)
    # 去掉最后一天
    df0 = df00[:-1].copy()
    #整理格式
    df0['close'] = df0['close'].astype(float)
    df0['open'] = df0['open'].astype(float)
    df0['high'] = df0['high'].astype(float)
    df0['low'] = df0['low'].astype(float)
    # 获取合约eLSA指标
    try:
        df0_eLSA = eLSADf_dict[name].copy()
        df0 = pd.merge(df0, df0_eLSA, how='left', on='time')
        del df0['longR'], df0['shortR']
        df0['eLSAR'] = df0['eLSA'] / df0['eLSA'].shift()  #可选
        # df0['eLSARR'] = df0['eLSAR'] / df0['eLSAR'].shift() #可选
    except:
        df0['eLSA'] = np.nan
    # 获取合约eLSOI指标
    try:
        df0_eLSOI = eLSOIDf_dict[name].copy()
        df0 = pd.merge(df0, df0_eLSOI, how='left', on='time')
        del df0['longR'], df0['shortR']
        df0['eLSOIR'] = df0['eLSOI'] / df0['eLSOI'].shift()  #可选
        # df0['eLSOIRR'] = df0['eLSOIR'] / df0['eLSOIR'].shift()  # 可选
    except:
        df0['eLSOI'] = np.nan
    # 获取合约LSA指标
    try:
        df0_LSA = LSADf_dict[name].copy()
        df0 = pd.merge(df0, df0_LSA, how='left', on='time')
        del df0['longR'], df0['shortR']
        # df0['LSAR'] = df0['LSA'] / df0['LSA'].shift()
    except:
        df0['LSA'] = np.nan
    #其他特殊信号计算
    df0['ELSASaELSOI'] = df0['eLSA'] + df0['eLSOI']
    df0['ELSASaELSOIR'] = df0['ELSASaELSOI'] / df0['ELSASaELSOI'].shift()
    # print(df0)
    if len(df0) > 3 + nD:
        '''p2-买卖点的择时算法——————————————————————————————————————————————————————'''
        '''p2.1-计算elSA做空值符合条件的连续天数——————————————————————————————————————————————————————'''
        df0['changeR'] = df0['close'] / df0['close'].shift(1)
        df0 = df0[1:].copy()
        df0.reset_index(inplace=True, drop=True)
        # 计算elsa连续大于eLSAS的天数
        for index, row in df0.iterrows():
            num = 0
            if row['eLSA'] < eLSAS:
                while True:
                    num += 1
                    if index - num >= 0 and df0.loc[index - num, 'eLSA'] < eLSAS:
                        pass
                    else:
                        break
            df0.loc[index, 'lowCont'] = num
        df_result = pd.DataFrame()
        # df_result['00'] = 0
        t_list = []
        num = 0
        '''p2.2-根据eLSA筛选的片段切割出来计算df_result——————————————————————————————————————————————————————'''
        for index, row in df0.iterrows():
            if row['lowCont'] == nD and index != len(df0) - 1:
                df0.loc[index, 'sig'] = 'shortIn'
                t_list.append([])
                t_list[num].append(index)
            if (df0.loc[index, 'lowCont'] == 0 and index > 0) or index == len(df0) - 1:
                if df0.loc[index - 1, 'lowCont'] >= nD:
                    df0.loc[index, 'sig'] = 'shortOut'
                    t_list[num].append(index)
                    num += 1
        # print(df0)
        if t_list:
            df_result = pd.DataFrame()
            # df_result['00'] = 0
            result_index = -1
            # print(t_list)
            #根据序号提取eLSAS值初步筛选的片段
            for tl in t_list:
                amt = df0.loc[tl[0] - 1, 'amount']
                # print(amt)
                df_part = df0[tl[0]:tl[1]]
                result_index += 1
                # print(df_part)
                '''p2.3-计算df_result前插入其他固定值筛选（可选）——————————————————————————————————————————————————————'''
                df_part = df_part.copy()
                df_part = df_part[df_part['eLSOI'] < eLSOIS]
                df_part = df_part[df_part['ELSASaELSOI'] < ELSASaELSOIS]
                # df_part = df_part[df_part['eLSOIRR'] <1.05]
                '''p2.end-抽出片段后进行前复权（可选）——————————————————————————————————————————————————————'''
                # print(df_part)
                if not df_part.empty:
                    # 抽掉一些交易日后需要进行前复权
                    basic_parameter = df_part.iloc[0]['open']
                    # print(df_part)
                    for index, row in df_part.iterrows():
                        # print(basic_parameter)
                        change_parameter = basic_parameter / row['open']
                        df_part.loc[index, 'open'] = row['open'] * change_parameter
                        df_part.loc[index, 'high'] = row['high'] * change_parameter
                        df_part.loc[index, 'low'] = row['low'] * change_parameter
                        basic_parameter = df_part.loc[index, 'close'] = row['close'] * change_parameter
                # print(df_part)
                '''p3-df_result最终计算模块——————————————————————————————————————————————————————'''
                if not df_part.empty:
                    # 添加参数到df_result
                    df_result.loc[result_index, 'name'] = name
                    df_result.loc[result_index, 'amt'] = amt
                    df_result.loc[result_index, 'staT'] = df_part.iloc[0]['time']
                    df_result.loc[result_index, 'holdT'] = len(df_part)
                    df_result.loc[result_index, 'staP'] = staP = df_part.iloc[0]['open']
                    df_result.loc[result_index, 'endP'] = endP = df_part.iloc[-1]['close']
                    df_result.loc[result_index, 'maxP'] = maxP = max(df_part['high'])
                    df_result.loc[result_index, 'minP'] = minP = min(df_part['low'])
                    # 计算
                    maxLossLvR, maxPrftLvR, maxLossLvPsR, maxPrftLvPsR, endGetLvPsR = standard_getR_calculate(
                        lv, pos, stpPrR, stpLsR, 'short', staP, endP, maxP, minP)
                    # 计算结果添加
                    df_result.loc[result_index, 'mLL'] = maxLossLvR
                    df_result.loc[result_index, 'mPL'] = maxPrftLvR
                    df_result.loc[result_index, 'mLLP'] = maxLossLvPsR
                    df_result.loc[result_index, 'mPLP'] = maxPrftLvPsR
                    df_result.loc[result_index, 'get'] = endGetLvPsR
                    print(df_result)
                    '''px-重大收益率临时测试模块——————————————————————————————————————————————————————'''
                    # if (endGetLvPsR > 1.2 or endGetLvPsR < 0.8) and amt > 20000000:
                    #     print(df_part)
                    #     print(
                    #         '---------------------------------------------------------------------------------------------------------------',
                    #         endGetLvPsR)
                else:
                    pass
    else:
        df_result = pd.DataFrame()
    # print(df0)
    # print(df_result)
    return df_result


def analyse_oneSit_allSwap(startT, endT, amtLmt, stpPrR, stpLsR, lv, pos, nD,
                           eLSAS, eLSOIS, ELSASaELSOIS):
    #遍历所有参数，必须放在开头
    parameterDict = dict(locals())
    # print(parameterDict)
    #创建保存地址
    goalStress0 = (r'D:\python\financial engineer\BTC\exchange_strategy\eLSA\analyse\eLSA2_oneSit'
                   r'_allSwap_data\{}\{}'.format(exchange, bar))
    goalStress1 = goalStress0 + r'\\'
    valid_input_num = 0
    for keyWord, valueWord in parameterDict.items():
        valid_input_num += 1
        if valid_input_num >= 3:
            # print(keyWord, valueWord)
            goalStress1 += '{}{}_'.format(keyWord, valueWord)
    if os.path.exists(goalStress1):
        print(goalStress1)
        df = pd.read_csv(goalStress1)
    else:
        goalT_swap_list = []
        for dfs in swapDf_dict.values():
            goalT_swap_list.append(dfs.iloc[0]['swap'])
        # print(goalT_swap_list)
        # 构造df
        df = pd.DataFrame()
        for name in goalT_swap_list:
            df1 = analyse_oneSit_oneSwap(name, stpPrR, stpLsR, lv, pos, nD, eLSAS,
                                         eLSOIS, ELSASaELSOIS)
            df = pd.concat([df, df1], ignore_index=True)
        # print(df)
        #保存
        try:
            df = df.sort_values(by='staT', ascending=True)
            df.reset_index(inplace=True, drop=True)
        except:
            pass
        way = goalStress0
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(goalStress1, index=False, encoding='utf-8-sig')
    # 裁剪限定时间内片段并计算时段内收益
    del df['maxP'], df['minP']
    # 裁剪
    df['staT'] = pd.to_datetime(df['staT'])
    startT = pd.to_datetime(startT)
    endT = pd.to_datetime(endT)
    df = df[df['staT'] <= endT]
    df = df[df['staT'] >= startT]
    # 排除性结果加算
    # print(df)
    for index, row in df.iterrows():
        if row['amt'] < amtLmt:
            df = df.drop(index)
    #计算结果
    df.reset_index(inplace=True, drop=True)
    df['get'] = df['get'] * 0.998  #将手续费纳入考虑
    df['cumG'] = df['get'].cumprod()
    mulGet=df.iloc[-1]['cumG']
    # mulGet = math.prod(list(df['get']))
    # varGet = statistics.variance(list(df['get']))
    print(df)
    # print(mulGet, varGet)
    # print('')
    return mulGet


def analyse_allSit_allSwap_someT(startT, endT):
    """本函数基于上级函数计算并储存的data，更新日期后可删除data再次计算"""
    '''
    范例：
    amtLmt_LS = [10000000, 20000000, 30000000]
    stpPrR_LS = [10]
    stpLsR_LS = [0]
    lv_LS = [2, 3, 4, 5]
    pos_LS = [0.3, 0.5, 0.7]
    nD_LS = [2, 3, 4]
    eLSAS_LS = [0.4, 0.5, 0.55, 0.6, 0.7]
    eLSOIS_LS = [1, 1.1, 1.15, 1.2, 1.3]
    ELSASaELSOIS_LS = [1.45, 1.55, 1.6, 1.65, 1.75]
    '''
    amtLmt_LS = [10000000, 20000000, 30000000]
    stpPrR_LS = [10]
    stpLsR_LS = [0]
    lv_LS = [2, 3, 4, 5]
    pos_LS = [0.3, 0.5]
    nD_LS = [2, 3, 4]
    eLSAS_LS = [0.55, 0.6, 0.7, 0.8, 1, 100]
    eLSOIS_LS = [1, 1.1, 1.15, 1.2, 1.3]
    ELSASaELSOIS_LS = [1.5, 1.6, 1.7]
    calculateNum = (len(amtLmt_LS) * len(stpPrR_LS) * len(stpLsR_LS) * len(lv_LS) * len(pos_LS) * len(nD_LS)
                    * len(eLSAS_LS) * len(eLSOIS_LS) * len(ELSASaELSOIS_LS))
    num = 0
    df = pd.DataFrame()
    for amtLmt in amtLmt_LS:
        for stpPrR in stpPrR_LS:
            for stpLsR in stpLsR_LS:
                for lv in lv_LS:
                    for pos in pos_LS:
                        for nD in nD_LS:
                            for eLSAS in eLSAS_LS:
                                for eLSOIS in eLSOIS_LS:
                                    for ELSASaELSOIS in ELSASaELSOIS_LS:
                                        num += 1
                                        nowT = str(datetime.datetime.now())[11:]
                                        print('{}/{} {}~{} amt{} stpPrR{} stpLsR{} lv{} pos{} nD{} eLSAS{} eLSOIS{} '
                                              'ELSAS{} T{}'
                                              .format(num, calculateNum, startT, endT, amtLmt, stpPrR, stpLsR, lv,
                                                      pos, nD, eLSAS, eLSOIS, ELSASaELSOIS, nowT), end=' ')
                                        result = analyse_oneSit_allSwap(startT, endT, amtLmt, stpPrR, stpLsR, lv,
                                                                        pos, nD, eLSAS, eLSOIS, ELSASaELSOIS)
                                        print('result={}'.format(result))
                                        df.loc[num, 'amtLmt'] = amtLmt
                                        df.loc[num, 'stpPrR'] = stpPrR
                                        df.loc[num, 'stpLsR'] = stpLsR
                                        df.loc[num, 'lv'] = lv
                                        df.loc[num, 'pos'] = pos
                                        df.loc[num, 'nD'] = nD
                                        df.loc[num, 'eLSAS'] = eLSAS
                                        df.loc[num, 'eLSOIS'] = eLSOIS
                                        df.loc[num, 'ELSAS'] = ELSASaELSOIS
                                        df.loc[num, 'result'] = result
    df = df.sort_values(by='result', ascending=False)
    df.reset_index(inplace=True, drop=True)
    print(df)
    return df



def defineT(exchange):
    startT = pd.to_datetime('2024-06-01 00:00:00')
    for i in range(5):
        endT = startT + relativedelta(months=6)
        print(startT, endT)
        '''群参测试'''
        df = analyse_allSit_allSwap_someT(startT, endT)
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
    Authorization = os.getenv("API_AUTHORIZATION", "")
    exchange = 'okx'
    bar = '1d'
    # corp_list=standard_filter_okxETFandCORP()
    swapDf_dict = standard_get_swapDf_dict_list({}, exchange, bar)
    eLSOIDf_dict = standard_get_eLSOIDf_dict_list({}, exchange, bar)
    eLSADf_dict = standard_get_eLSADf_dict_list({}, exchange, bar)
    LSADf_dict = standard_get_LSADf_dict_list({}, exchange, bar)
    # analyse_oneSit_oneSwap('H-USDT-SWAP', 10, 0, 2, 0.5, 2,
    #                        0.55, 1.15, 1.6)
    analyse_oneSit_allSwap('2024-01-01', '2025-01-01', 20000000, 10, 0,
                           2, 0.5, 3, 0.55, 1.15, 1.6)
    # analyse_allSit_allSwap_someT('2025-01-01', '2027-01-01')
    # defineT(exchange)
