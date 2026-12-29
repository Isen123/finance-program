import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
规则：去除首日，首跌后做空，10个交易日内有效
猜想：添加大涨为前置条件，未盈利延长持有1日
'''


def analyse_oneSwap(name, bar, lever, position, stopProfit, preTrade_list, exchange):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_dat'
                     r'abase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, name))
    # print(df)
    try:
        d0R = round(df.iloc[0]['close'] / df.iloc[0]['open'] - 1, 4)
        d1R = round(df.iloc[1]['close'] / df.iloc[1]['open'] - 1, 4)
    except:
        d0R = d1R = 1
    # print(d0R, d1R)
    #去除首日算法
    df['change'] = df['close'] / df['close'].shift(1)
    df.dropna(inplace=True)
    df.reset_index(inplace=True, drop=True)
    #计算其他参数
    df['get'] = 2 - df['change']
    df['maxGet'] = 2 - df['low'] / df['open']
    df['noLeverMDD'] = 1 - df['high'] / df['open']
    # print(df)
    goal_index = -1
    #寻找合格的买入日期
    for index, row in df.iterrows():
        #筛选首跌超5%
        if row['get'] > 1.00:
            goal_index = int(index) + 1
            break
        elif index > 10:
            goal_index = -1
            break
    # print(goal_index)
    if goal_index != -1:
        goal_message = df.loc[goal_index]
        last_message = df.loc[goal_index - 1]
        # print(goal_message)
        #加入止盈计算收益
        if goal_message['get'] < stopProfit:
            get = goal_message['get']
        else:
            get = stopProfit
        # print(get)
        #加入杠杆和爆仓情况计算收益
        lever_MDD = goal_message['noLeverMDD'] * lever
        if lever_MDD < -1:
            lever_get = 0
        else:
            lever_get = (get - 1) * lever + 1
        # print(lever_MDD, lever_get)
        #加入仓位条件计算收益
        pos_lever_get = (lever_get - 1) * position + 1
        # print(pos_lever_get)
        #加入成交量计算收益
        if last_message['amount'] < 70000000 or (name.split('-')[0] in preTrade_list):
            pos_lever_amt_get = 1
        else:
            pos_lever_amt_get = pos_lever_get
        # 构建返回df
        goalT = goal_message['time']
        maxGet = goal_message['maxGet']
        amount = last_message['amount']
        df_return = pd.DataFrame([[goalT, name, get, maxGet, lever_get, lever_MDD, pos_lever_get,
                                   pos_lever_amt_get, amount, d0R, d1R]],
                                 columns=['goalT', 'name', 'get', 'maxGet', 'levGet', 'levMDD', 'posLvGet',
                                          'poLvAmGt', 'amount', 'd0R', 'd1R'])
    else:
        df_return = pd.DataFrame()
    # print(df_return)
    return df_return


def analyse(startT, endT, bar, lever, position, stopProfit, preTrade_list, exchange):
    swapDf_list = []
    swap_fail_list = []

    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                           r'tabase\data\btc_{}\swap\all_swap\{}'.format(exchange, bar)):
        try:
            dfx = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_da'
                              r'tabase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, name))
            dfx['swap'] = name
            swapDf_list.append(dfx)
        except:
            swap_fail_list.append(name)
    # print('未纳入统计：{}'.format(swap_fail_list))
    #筛选合格时间
    startT = pd.to_datetime(startT)  # 字符串转时间格式
    endT = pd.to_datetime(endT)
    goalT_swap_list = []
    for dfs in swapDf_list:
        swapStartT = dfs.iloc[0]['time']
        swapStartT = pd.to_datetime(swapStartT)
        # print(swapStartT)
        if startT <= swapStartT < endT:
            goalT_swap_list.append(dfs.iloc[0]['swap'])
    # print(goalT_swap_list)
    #构造df
    df = pd.DataFrame()
    for name in goalT_swap_list:
        df1 = analyse_oneSwap(name, bar, lever, position, stopProfit, preTrade_list, exchange)
        if not df1.empty:
            df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='goalT', ascending=True)
    df['cumGet1'] = df['posLvGet'].cumprod()
    df['cumGet2'] = df['poLvAmGt'].cumprod()
    # print(df)
    # 精简df
    for index, row in df.iterrows():
        name = row['name'].split('-')[0]
        df.loc[index, 'name'] = name
    del df['levGet']
    # print(df)
    result = round(df.iloc[-1]['cumGet2'], 3)
    # print(result)
    return result
    return result


def analyse_all(exchange):
    startT = pd.to_datetime('2025-01-01 00:00:00')
    for i in range(15):
        endT = startT + relativedelta(months=1)
        print('\n{} {} to {}'.format(exchange, startT, endT))
        df = pd.DataFrame()
        num = 0
        for stopProfit in [30]:
            for lever in [2, 3, 4, 5, 6, 7, 8]:
                for position in [0.3,0.5, 0.7]:
                    num += 1
                    # print('计算{}--{}'.format(lever, position))
                    result = analyse(startT, endT, '1d', lever, position, stopProfit, preTrade_list, exchange)
                    df.loc[num, 'lev'] = lever
                    df.loc[num, 'pos'] = position
                    df.loc[num, 'result'] = result

        print(df)
        '''保存'''
        way = (r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_new_c'
               r'oin\analyse\SNC1_analyse_data')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}_{}_{}'.format(way, str(startT)[:10], str(endT)[:10], exchange),
                  index=False, encoding='utf-8-sig')
        startT = endT


if __name__ == '__main__':
    preTrade_list = []
    # print(analyse_oneSwap('WCT-USDT-SWAP', '1d', 7, 0.5, 100,preTrade_list, 'okx'))
    print(analyse('2026-01-01', '2026-06-01', '4h', 3,
                  0.7, 100, preTrade_list, 'okx'))
    # analyse_all('okx')

# for lever in [2, 3, 4, 5, 6, 7, 8, 9]:
# for position in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
#for stopProfit in [1.05, 1.07, 1.1, 1.2, 1.4, 1.6, 1.8, 2]
