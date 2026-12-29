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


def analyse_oneSwap(name, bar, lever, position, stopProfit, exchange):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_dat'
                     r'abase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, name))
    # print(df)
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
        if last_message['amount'] < 70000000:
            pos_lever_amt_get = 1
        else:
            pos_lever_amt_get = pos_lever_get
        # 构建返回df
        goalT = goal_message['time']
        maxGet = goal_message['maxGet']
        amount = last_message['amount']
        df_return = pd.DataFrame([[goalT, name, get, maxGet, lever_get,
                                   lever_MDD, pos_lever_get, pos_lever_amt_get, amount]],
                                 columns=['goalT', 'name', 'get', 'maxGet', 'levGet',
                                          'levMDD', 'posLvGet', 'poLvAmGt', 'amount'])
    else:
        df_return = pd.DataFrame()
    # print(df_return)
    return df_return


def analyse(startT, endT, bar, lever, position, stopProfit, exchange):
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
        df1 = analyse_oneSwap(name, bar, lever, position, stopProfit, exchange)
        if not df1.empty:
            df = pd.concat([df, df1], ignore_index=True)
    df = df.sort_values(by='goalT', ascending=True)
    df['cumGet1'] = df['posLvGet'].cumprod()
    df['cumGet2'] = df['poLvAmGt'].cumprod()
    # print(df)
    return df


def analyse_all(exchange):
    startT = pd.to_datetime('2025-01-01 00:00:00')
    endT = startT + relativedelta(months=1)
    for i in range(7):
        df = pd.DataFrame()
        for stopProfit in [3]:
            for lever in [2, 3, 4, 5, 6, 7, 8, 9]:
                for position in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
                    # print('计算{}--{}'.format(lever, position))
                    df0 = analyse(startT, endT, '1d', lever, position, stopProfit, exchange)
                    # print(df0)
                    result = round(df0.iloc[-1]['cumGet2'], 3)
                    df.loc['l{}'.format(lever), 'pos{}'.format(position)] = result
        print('\n{} {} to {}'.format(exchange, startT, endT))
        print(df)
        startT = startT + relativedelta(months=1)
        endT = endT + relativedelta(months=1)


if __name__ == '__main__':
    print(analyse_oneSwap('PUMP-USDT-SWAP', '1d', 7, 0.5, 100,'okex'))
    # print(analyse('2025-01-01', '2025-08-01', '1d', 7,
    #               0.5, 100.2,'okex'))
    # analyse_all('okex')

# for lever in [2, 3, 4, 5, 6, 7, 8, 9]:
# for position in [0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
#for stopProfit in [1.05, 1.07, 1.1, 1.2, 1.4, 1.6, 1.8, 2]
