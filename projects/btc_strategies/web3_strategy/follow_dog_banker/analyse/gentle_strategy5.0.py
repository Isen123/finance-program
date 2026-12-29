import os
import pandas as pd


pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)

"""
计划：编写庄4买入量三循环识别
注意：最大回撤应按时间序列计算
下一版本改进：p2_analyse_LPR_LT_oneSit在上级多次调用下出现重复计算内容
"""


def filter_one_banker(banker_code):
    if banker_code == 'banker2':
        goal_profit = -10000000000000
        goal_vol = -100000
    elif banker_code == 'banker4':
        goal_profit = -10000000000000
        goal_vol = -10000000000000
    # 路径列表
    df_coin_path_li = []
    del_li = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\BTC\web3_strategy\follow_do'
                           r'g_banker\data\banker_1m\{}'.format(banker_code)):
        # print(name)
        df_coin_path_li.append(name)
    for coin_address in df_coin_path_li:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\web3_strategy\follow_dog'
                         r'_banker\data\banker_1m\{}\{}'.format(banker_code, coin_address))
        # print(df)
        profit = df.loc[0, 'profit']
        cum_vol = df.iloc[-1]['cum vol']
        # print(profit, cum_vol)
        if profit < goal_profit or cum_vol < goal_vol:
            del_li.append(coin_address)
    new_li = [x for x in df_coin_path_li if x not in del_li]
    # print(df_coin_path_li)
    # print('过滤表：')
    # print(del_li)
    # print('新表：')
    # print(new_li)
    return new_li


def p1_analyse_coin_end_segment(df_li):
    # print(df_li[0])
    new_df_li = []
    fake_or_going_coin_li = []
    for test_df in df_li:
        #判定起止片段
        test_df['1MR'] = test_df['close'] / test_df['open']
        test_df['close-15'] = test_df['close'].shift(15)
        test_df['15MR'] = test_df['close'] / test_df['close-15']
        end_index = 0
        for index, row in test_df.iterrows():
            if row['1MR'] < 0.6:
                end_index = index
                # print(111,end_index)
                break
            elif row['15MR'] < 0.6:
                end_index = index - 15
                # print(222,end_index)
                break
        # print(test_df)
        if end_index == 0:
            test_df = test_df.iloc[0:1].copy()
            fake_or_going_coin_li.append(test_df)
        else:
            test_df = test_df.iloc[0:end_index].copy()
            new_df_li.append(test_df)
    print('在起止片段分析中检测出的假币或运行中币：')
    print(fake_or_going_coin_li)
    return new_df_li


def p2_analyse_LPR_LT(df_li, LT_li, LP_li, LR_li):
    df_result_list = []
    for LT in LT_li:
        for LP in LP_li:
            for LR in LR_li:
                df_result = p2_analyse_LPR_LT_oneSit(df_li, LT, LP, LR)
                df_result_list.append(df_result)
    # for x in df_result_list:
    #     print(x)
    return df_result_list


def p2_analyse_LPR_LT_oneSit(df_li, LT, LP, LR):
    # print(LT, LP, LR)
    df_result = pd.DataFrame()
    num = -1
    for df in df_li:
        num += 1
        # print('单个coin完整有效片段：')
        # print(df)
        # 添加重要信息-------------------------
        df['time'] = pd.to_datetime(df['time'])
        address = df.loc[0, 'address']
        df_result.loc[num, 'address'] = address
        name = df.loc[0, 'name']
        df_result.loc[num, 'name'] = name
        openT = df.iloc[0]['time']
        df_result.loc[num, 'openT'] = openT
        openP = df.iloc[1]['close']
        df_result.loc[num, 'openP'] = openP
        maxP = df['close'].max()
        df_result.loc[num, 'maxP'] = maxP
        maxR = maxP / openP
        df_result.loc[num, 'maxR'] = maxR
        duringT = (df.iloc[-1]['time'] - df.loc[0, 'time']).seconds / 60
        df_result.loc[num, 'duringT'] = duringT
        #限定时间前置信息计算
        # print(df)
        # print(LT, len(df))
        # LTP = df[df['time'] == openT + pd.Timedelta(minutes=LT)]
        # print(LTP)
        if LT < len(df) - 1:
            LTP = df.iloc[LT]['close']
        else:
            LTP = 10000000000
        # print(LTP)
        df_result.loc[num, '{}P'.format(LT)] = LTP
        LTR = LTP / openP
        df_result.loc[num, '{}R'.format(LT)] = LTR
        #限定时间的价格
        if LP:
            if LTP <= LP:
                df_result.loc[num, '{}T_{}P'.format(LT, LP)] = 'yea!!'
            else:
                df_result.loc[num, '{}T_{}P'.format(LT, LP)] = 'no!!'
        #限定时间的涨幅
        if LR:
            if LTR <= LR:
                df_result.loc[num, '{}T_{}R'.format(LT, LR)] = 'yea!!'
            else:
                df_result.loc[num, '{}T_{}R'.format(LT, LR)] = 'no!!'
    # print(df_result)
    return df_result


def px_analyse_sell(df_li, df_result_list, buyPosit_li, SP_li, SR_li):
    px_analyse_sell_oneSit(df_li, df_result_list[0], buyPosit_li[0], SP_li[0], SR_li[0])


def px_analyse_sell_oneSit(df_li, df_result, buyPosit, SP, SR):
    if SP and SR:
        print('SP SR同时存在！！！')
        print(1 / 0)
    if SP:
        seg = len(SP)
    else:
        seg = len(SR)
    # print(buyPosit, SP, SR, seg)
    #计算每一阶段的收益
    if SP:
        for index, row in df_result.iterrows():
            for seg_num in range(1, seg + 1):
                if row['openP'] * 1.1 < SP[seg_num - 1] < row['maxP']:
                    df_result.loc[index, 's{}R'.format(seg_num)] = SP[seg_num - 1] / row['openP']
                elif row['openP'] * 1.1 >= SP[seg_num - 1]:
                    df_result.loc[index, 's{}R'.format(seg_num)] = 1
                else:
                    df_result.loc[index, 's{}R'.format(seg_num)] = 0
    #计算所有阶段的平均收益
    for index, row in df_result.iterrows():
        sell_ave_R_list = []
        for seg_num in range(1, seg + 1):
            sell_ave_R_list.append(row['s{}R'.format(seg_num)])
        #未加入仓位的计算结果
        sAveR = sum(sell_ave_R_list) / len(sell_ave_R_list)
        # print(sAveR)
        #加入仓位的计算结果
        sAveR = (sAveR - 1) * buyPosit + 1
        #加入手续费
        sAveR = sAveR * 0.98
        # print(sAveR)
        df_result.loc[index, 'sAveR'] = sAveR
        # 排除其他条件被排除的
        for situation_filt in list(row):
            if situation_filt == 'no!!':
                df_result.loc[index, 'sAveR_flt'] = 1
                break
            elif situation_filt == 'yea!!':
                df_result.loc[index, 'sAveR_flt'] = sAveR
                break

    df_result['{}sit_{}SP_sum'.format(buyPosit, SP)] = df_result['sAveR_flt'].cumprod()
    print(df_result)


def analyse_one_banker_all_sit(banker_code, LT_li, LP_li, LR_li, buyPosit_li, SP_li, SR_li,
                               MP_li=None, MR_li=None, mHoldT_li=None, coinMDD_li=None):
    coin_li = filter_one_banker(banker_code)
    df_li = []
    for coin_address in coin_li:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\web3_strategy\follow_d'
                         r'og_banker\data\banker_1m\{}\{}'.format(banker_code, coin_address))
        df_li.append(df)
    # print(df_li[0])
    '''买入筛选条件：LT_li+LR_li+LP_li, coinMDD_li'''
    # 筛除交易中币或假币
    df_li = p1_analyse_coin_end_segment(df_li)
    # LT_li+LR_li+LP_li部分
    df_result_list = p2_analyse_LPR_LT(df_li, LT_li, LP_li, LR_li)
    print(df_result_list)

    '''卖出分析阶段'''
    # px_analyse_sell(df_li, df_result_list, buyPosit_li, SP_li, SR_li)


if __name__ == '__main__':
    '''
    计算变量：LT
    判断变量：LR,LP,MR,MP,mHoldT,coinMDD
    '''
    # filter_one_banker('banker2')

    analyse_one_banker_all_sit('banker2', [1, 10], [0.06, 1], [None],
                               [0.4], [[0.07, 0.1], [0.1]], [None])
