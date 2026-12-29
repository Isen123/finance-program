import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def analyse_oneSit(code, df_dict,exchange):
    """本函数用于计算单个参数在所有月份的表现以及收益稳定指数，并制作df"""
    df0 = pd.DataFrame()
    #精简名词（自定义）
    code_viceIndex = 'ctB-mHB-stpPr-stpLs-lv-ps_{}'.format(exchange)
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


def analyse_allSit(exchange):
    df0_dict = {}
    startT = pd.to_datetime('2025-01-01 00:00:00')
    for i in range(9):
        endT = startT + relativedelta(months=1)
        # print(startT, endT)
        dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_new_c'
                          r'oin\analyse\SNC4_analyse_data\{}_{}_{}'.format(str(startT)[:10], str(endT)[:10], exchange))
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
        df_p = analyse_oneSit(row, df0_dict,exchange)
        df = pd.concat([df, df_p], ignore_index=True)
        # if num == 3:
        #     break
    print(df)
    '''保存'''
    way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_ne'
           r'w_coin\analyse\SNC4a_data')
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, exchange), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # analyse_oneSit('okex')
    analyse_allSit('bnc')
