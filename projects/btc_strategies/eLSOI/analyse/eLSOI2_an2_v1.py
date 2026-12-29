import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta
import math

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 1200)


def analyse_oneSit(code, df_dict, exchange, simple_nouns):
    """本函数用于计算单个参数在所有月份的表现以及收益稳定指数，并制作df"""
    df0 = pd.DataFrame()
    #精简名词（自定义）
    code_viceIndex = '{}__{}'.format(simple_nouns, exchange)
    df0.loc[0, code_viceIndex] = str(list(code)[:-1])[1:-1]
    '''在不同月份中取出目标参数收益情况并计算加工'''
    for item in df_dict.items():
        tx = item[0].split('_')[0][:7]
        dfx = item[1]
        goal_row = None
        for index, row in dfx.iterrows():
            same_num = 0
            for i in range(len(code) - 1):
                if row.iloc[i] == code.iloc[i]:
                    same_num += 1
            if same_num == len(code) - 1:
                goal_row = row
        df0.loc[0, tx] = goal_row.iloc[-1]
        # print(goal_row)
    print(df0)
    return df0


def analyse_allSit(startT, exchange, goal_defineT_data_way, simple_nouns, month_interval,month_num):
    df0_dict = {}
    startT = pd.to_datetime(startT)
    for i in range(month_num):
        endT = startT + relativedelta(months=month_interval)
        # print(startT, endT)
        dfx = pd.read_csv(r'{}\{}_{}_{}'.format(goal_defineT_data_way, str(startT)[:10],
                                                str(endT)[:10], exchange))
        df0_dict['{}_{}'.format(str(startT)[:10], exchange)] = dfx
        startT = endT
    # print(df0_dict)
    df_example = list(df0_dict.items())[0][1]
    df = pd.DataFrame()
    num = 0
    for index, row in df_example.iterrows():
        # print(row)
        num += 1
        print('{}/{}'.format(num, len(df_example)))
        df_p = analyse_oneSit(row, df0_dict, exchange, simple_nouns)
        df = pd.concat([df, df_p], ignore_index=True)
        # if num == 3:
        #     break
    print(df)
    '''保存'''
    way = goal_defineT_data_way
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}_m{}'.format(way, exchange, month_interval), index=False, encoding='utf-8-sig')


def analyse(startT, exchange, goal_defineT_data_way, month_interval,month_num):
    df = pd.read_csv(r'{}\{}_m{}'.format(goal_defineT_data_way, exchange, month_interval))

    # print(df)
    for index, row in df.iterrows():
        #通过条件getLs索引可条件计算月份，1开始可计算所有月份，2开始则排除第一个月
        getLs = list(row)[1:]
        # print(getLs)
        mulGet = math.prod(getLs)
        addGet = sum(getLs)
        xRate = mulGet / (addGet + 0.01)
        df.loc[index, 'mulG'] = round(mulGet, 3)
        df.loc[index, 'addG'] = round(addGet, 3)
        df.loc[index, 'mulG/addG'] = round(xRate, 3)
    df = df.sort_values(by='mulG/addG', ascending=False)
    print(df[:1000])


if __name__ == '__main__':
    the_exchange = 'okx'
    the_month_interval = 3
    the_month_num = 8
    the_startT = '2024-04-01 00:00:00'
    the_simple_nouns = 'faR-riR-nD-stpP-stpL-l-p'
    the_goal_defineT_data_way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_stra'
                                 r'tegy\eLSOI\analyse\eLSOI2_defineT_data')
    #第一步
    # analyse_allSit(the_startT, the_exchange, the_goal_defineT_data_way, the_simple_nouns,
    #                the_month_interval,the_month_num)
    #第二步
    analyse(the_startT, the_exchange, the_goal_defineT_data_way, the_month_interval,the_month_num)
