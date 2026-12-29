import os
import pandas as pd
import urllib3
import copy

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

"""
买入筛选条件：LT_list+LR_list+LP_list, coinMDD_list
卖出条件：coinMDD_list, mHoldT_list， mR_list, mP_list
买卖情况：sellSegment, buyPosition

计划：编写庄4买入量三循环识别
注意：最大回撤应按时间序列计算
"""


def filter_one_banker(banker_code):
    if banker_code == 'banker2':
        goal_profit = -10000000000000
        goal_vol = 100000
    elif banker_code == 'banker4':
        goal_profit = -10000000000000
        goal_vol = -10000000000000
    # 路径列表
    df_coin_path_list = []
    del_list = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow'
                           r'_strategy\data\banker_1m\{}'.format(banker_code)):
        # print(name)
        df_coin_path_list.append(name)
    for coin_address in df_coin_path_list:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow'
                         r'_strategy\data\banker_1m\{}\{}'.format(banker_code, coin_address))
        # print(df)
        profit = df.loc[0, 'profit']
        cum_vol = df.iloc[-1]['cum vol']
        # print(profit, cum_vol)
        if profit < goal_profit or cum_vol < goal_vol:
            del_list.append(coin_address)
    new_list = [x for x in df_coin_path_list if x not in del_list]
    # print(df_coin_path_list)
    # print('过滤表：')
    # print(del_list)
    # print('新表：')
    # print(new_list)
    return new_list


def p1_analyse_coin_end_segment(df_list):
    # print(df_list[0])
    new_df_list = []
    fake_or_going_coin_list = []
    for test_df in df_list:
        #判定起止片段
        test_df['1mR'] = test_df['close'] / test_df['open']
        test_df['close-15'] = test_df['close'].shift(15)
        test_df['15mR'] = test_df['close'] / test_df['close-15']
        end_index = 0
        for index, row in test_df.iterrows():
            if row['1mR'] < 0.6:
                end_index = index
                # print(111,end_index)
                break
            elif row['15mR'] < 0.6:
                end_index = index - 15
                # print(222,end_index)
                break
        # print(test_df)
        if end_index == 0:
            test_df = test_df.iloc[0:1].copy()
            fake_or_going_coin_list.append(test_df)
        else:
            test_df = test_df.iloc[0:end_index].copy()
            new_df_list.append(test_df)
    print('在起止片段分析中检测出的假币或运行中币：')
    print(fake_or_going_coin_list)
    return new_df_list


def p2_analyse_LPR_LT(df_list, LT_list, LR_list, LP_list):
    df_result = pd.DataFrame()
    num = -1
    for df in df_list:
        num += 1
        # print('单个coin完整有效片段：')
        # print(df)
        #添加重要信息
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
        duringT = (df.iloc[-1]['time'] - df.loc[0, 'time']).seconds / 60
        df_result.loc[num, 'duringT'] = duringT


        for limitT in LT_list:
            try:
                '''120R指120min对开盘价收益率，120MR指最高价对120min收益率'''
                LTP = df[df['time'] == openT + pd.Timedelta(minutes=limitT)]
                LTP = LTP['close'].iloc[0]
                df_result.loc[num, '{}P'.format(limitT)] = LTP
                LTR = LTP / openP
                df_result.loc[num, '{}R'.format(limitT)] = LTR
                # 计算限定买入时间之前的最close
                df_part0 = df.iloc[:limitT].copy()
                LTMPa = df_part0['close'].max()
                df_result.loc[num, '{}MPa'.format(limitT)] = LTMPa
                # 计算限定买入时间之后的最close
                df_part1 = df.iloc[limitT:].copy()
                LTMPb = df_part1['close'].max()
                df_result.loc[num, '{}MPb'.format(limitT)] = LTMPb
                LTMR = LTMPb / LTP
                df_result.loc[num, '{}MR'.format(limitT)] = LTMR
            except:
                # print('{}  {} 未达到 {}min'.format(address, name, limitT))
                pass
    print(df_result)
    # if LR_list:
    #     LPR_list=LR_list
    #     LPR_mode='R'
    # else:
    #     LPR_list = LP_list
    #     LPR_mode = 'P'
    # if mR_list:
    #     mPR_list=mR_list
    #     mPR_mode='R'
    # else:
    #     mPR_list = mP_list
    #     mPR_mode = 'P'
    # for LT in LT_list:


def p2_analyse_LPR_LT_one_sit(df_list, LT, LPR, LPR_mode):
    print(LT, LPR, LPR_mode, )
    pass


def analyse_one_banker_all_sit(banker_code, LT_list, LR_list, LP_list, mR_list, mP_list, sellSegment,
                               buyPosition, mHoldT_list=None, coinMDD_list=None):
    coin_list = filter_one_banker(banker_code)
    df_list = []
    for coin_address in coin_list:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow_s'
                         r'trategy\data\banker_1m\{}\{}'.format(banker_code, coin_address))
        df_list.append(df)
    # print(df_list[0])
    df_list = p1_analyse_coin_end_segment(df_list)

    p2_analyse_LPR_LT(df_list, LT_list, LR_list, LP_list)


if __name__ == '__main__':
    '''
    计算变量：LT
    判断变量：LR,LP,mR,mP,mHoldT,coinMDD
    '''
    # filter_one_banker('banker2')
    # analyse_one_banker_one_sit('banker2', 1.1, 20, 200, coinMDD)
    # p1_analyse_coin_end_segment([pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden'
    #                                   r'_dog_stratigies\follow_dog_banker\new_coin_1h\banker_1'
    #                                   r'm\banker4\BMLDgxhqtsxZCWAGDqT54dJgmJt3d5J3w64rKzGJroZz')])

    analyse_one_banker_all_sit('banker4', [120, 330], None, [0.011, 0.012],
                               None, [0.015, 0.02], 2, 0.5)
