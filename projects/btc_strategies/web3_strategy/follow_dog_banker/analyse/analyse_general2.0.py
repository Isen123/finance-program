import os
import pandas as pd
import urllib3
import copy

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)

"""
一维变量：买入时点涨幅过滤程度+最大持有时长=最大收益率（对开盘or对买点），盘中回撤
多维变量：策略回撤，
"""

def filter_one_banker(banker_code):
    if banker_code == 'banker2':
        goal_profit = -10000000000000
        goal_vol = 100000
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
    # print(del_list)
    # print(new_list)
    return new_list


def analyse_one_coin(banker_code, coin_address, limitT_list):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow_'
                     r'strategy\data\banker_1m\{}\{}'.format(banker_code, coin_address))
    '''庄1回测法'''
    df['time'] = pd.to_datetime(df['time'])
    df['1mR'] = df['close'] / df['open']
    #砸盘检测庄家
    crush_index_list = []
    for index, row in df.iterrows():
        if row['1mR'] < 0.5:
            crush_index_list.append(index)
    # print(df)
    #1拉
    rate1 = df.loc[crush_index_list[0], 'open'] / df.loc[1, 'open']
    rate1T = (df.loc[crush_index_list[0], 'time'] - df.loc[1, 'time']).seconds / 60
    #2拉
    # rate2 = 0
    # rate2T = 0
    # try:
    #     rate2 = df.loc[crush_index_list[1], 'open'] / df.loc[crush_index_list[0], 'low']
    #     rate2T = (df.loc[crush_index_list[1], 'time'] - df.loc[crush_index_list[0], 'time']).seconds / 60
    # except:
    #     pass
    # 计算盘中最大回撤
    dfx = df.iloc[0:crush_index_list[0]].copy()
    maxP = 0
    for index, row in dfx.iterrows():
        dfx.loc[index, 'maxP'] = max(maxP, row['close'])
        if row['close'] > maxP:
            maxP = row['close']
    dfx['drawdown'] = dfx['close'] / dfx['maxP'] - 1
    # print(dfx)
    coin_Drawdown = dfx['drawdown'].min()
    # 其他重要数据
    openT = df.loc[0, 'time']
    name = df.loc[0, 'name']
    address = df.loc[0, 'address']
    open_price = df.loc[1, 'close']
    '''平缓策略回测数据'''
    earlyR_list = []
    for earlyT in limitT_list:
        try:
            rr = round(df[df['time'] == openT + pd.Timedelta(minutes=earlyT)]['close'].iloc[0] /
                       df.loc[1, 'close'], 3)
            earlyR_list.append(rr)
        except:
            pass
    #把earlyR_list长度固定
    for i in range(len(earlyR_list), len(limitT_list)):
        earlyR_list.append(0)
    # print(earlyR_list)
    # print(r10, r20, r30, r40, r50, r60)
    return df, open_price, openT, name, address, earlyR_list, coin_Drawdown, rate1, rate1T



def analyse_one_banker(banker_code, goalR, starDay, endDay, limitT_list):
    df_coin_path_list = filter_one_banker(banker_code)
    # 变量路径列表
    df0 = pd.DataFrame()
    for coin_address in df_coin_path_list:
        # print('{} 计算中......'.format(coin_address))
        one_coin_message_list = []
        (df, open_price, openT, name, address,
         earlyR_list, coin_Drawdown, rate1, rate1T) = analyse_one_coin(banker_code, coin_address, limitT_list)
        for xx in [address, name, open_price, openT, rate1, rate1T, coin_Drawdown]:
            one_coin_message_list.append(xx)
        # 平缓策略变量
        for ra in earlyR_list:
            one_coin_message_list.append(ra)
            # 拼接
        df0 = pd.concat([df0, pd.DataFrame([one_coin_message_list])], ignore_index=True)
        # print('{}号 {} {} {} 计算完成'.format(num, name, openT, coin_address))
        # num += 1
    df0.rename(columns={0: 'address', 1: 'name', 2: 'openP', 3: 'openT',
                        4: 'rate1', 5: 'rate1T', 6: 'coin_DD'}, inplace=True)
    df0 = df0.sort_values('openT', ascending=False)
    print(df0)
    # 平缓策略调整
    ra_index = 8
    for ra in limitT_list:
        df0.rename(columns={ra_index: 'r{}'.format(ra)}, inplace=True)
        ra_index += 1



if __name__ == '__main__':
    # filter_one_banker('banker2')
    # print(analyse_one_coin('banker2', '7w5Tx39NnB23H6nnmHP2WNKGzSBpffP6rpDYhxqZYQji',
    #                        [20, 25, 30]))
    # 广谱表
    print(analyse_one_banker('banker2', 100000, '2024-10-01 00:00:00',
                             '2025-01-01 00:00:00', [10, 20]))
