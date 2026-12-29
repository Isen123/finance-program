import os
import pandas as pd
import urllib3

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def analyse_one_coin(banker_code, coin_address, limitT_list):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow_'
                     r'strategy\data\banker_1m\{}\{}'.format(banker_code, coin_address))
    '''庄1回测法'''
    df['time'] = pd.to_datetime(df['time'])
    df['1mR'] = df['close'] / df['open']
    #二段砸盘检测庄家
    crush_index_list = []
    for index, row in df.iterrows():
        if row['1mR'] < 0.3:
            crush_index_list.append(index)
    # print(df)
    #1拉
    rate1 = df.loc[crush_index_list[0], 'open'] / df.loc[1, 'open']
    rate1T = (df.loc[crush_index_list[0], 'time'] - df.loc[1, 'time']).seconds / 60
    #2拉
    rate2 = 0
    rate2T = 0
    try:
        rate2 = df.loc[crush_index_list[1], 'open'] / df.loc[crush_index_list[0], 'low']
        rate2T = (df.loc[crush_index_list[1], 'time'] - df.loc[crush_index_list[0], 'time']).seconds / 60
    except:
        pass
    # 其他重要数据
    openT = df.loc[0, 'time']
    name = df.loc[0, 'name']
    address = df.loc[0, 'address']
    '''平缓策略回测数据'''
    earlyR_list = []
    for earlyT in limitT_list:
        try:
            rr = round(df[df['time'] == openT + pd.Timedelta(minutes=earlyT)]['close'].iloc[0] /
                       df.loc[1, 'close'], 2)
            earlyR_list.append(rr)
        except:
            pass
    #把earlyR_list长度固定
    for i in range(len(earlyR_list), len(limitT_list)):
        earlyR_list.append(0)
    # print(earlyR_list)
    # print(r10, r20, r30, r40, r50, r60)
    return df.loc[1, 'open'], openT, rate1, rate1T, rate2, rate2T, name, address, earlyR_list


def analyse_one_banker(banker_code, goalR, starDay, endDay, limitT_list):
    print(banker_code, goalR, starDay, endDay, limitT_list)
    #路径列表
    df_coin_path_list = []
    for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\BTC\golden_dog_stratigies\banker_follow'
                           r'_strategy\data\banker_1m\{}'.format(banker_code)):
        # print(name)
        df_coin_path_list.append(name)
    # print(len(df_coin_path_list))
    # print(df_coin_path_list)
    num = 1
    #变量路径列表
    df0 = pd.DataFrame()
    for coin_address in df_coin_path_list:
        # print('{} 计算中......'.format(coin_address))
        one_coin_message_list = []
        (openP, openT, rate1, rate1T, rate2,
         rate2T, name, address, earlyR_list) = analyse_one_coin(banker_code, coin_address, limitT_list)
        one_coin_message_list.append(address)
        one_coin_message_list.append(openT)
        one_coin_message_list.append(openP)
        one_coin_message_list.append(name)
        one_coin_message_list.append(rate1)
        one_coin_message_list.append(rate1T)
        one_coin_message_list.append(rate2)
        one_coin_message_list.append(rate2T)
        # print()
        #平缓策略变量
        for ra in earlyR_list:
            one_coin_message_list.append(ra)
        #拼接
        df0 = pd.concat([df0, pd.DataFrame([one_coin_message_list])], ignore_index=True)
        # print('{}号 {} {} {} 计算完成'.format(num, name, openT, coin_address))
        num += 1
    df0.rename(columns={0: 'address', 1: 'openT', 2: 'openP', 3: 'name',
                        4: 'rate1', 5: 'rate1T', 6: 'rate2', 7: 'rate2T', }, inplace=True)
    #平缓策略调整
    ra_index = 8
    for ra in limitT_list:
        df0.rename(columns={ra_index: 'r{}'.format(ra)}, inplace=True)
        ra_index += 1
    df0['openT'] = pd.to_datetime(df0['openT'])
    df0 = df0.sort_values(by='openT', ascending=False)
    df0.reset_index(inplace=True, drop=True)
    '''平缓检测'''
    getR_list = []
    max_drawdown_list = []
    kalmar2_rate_list = []
    # print(df0)
    for goalT in limitT_list:
        df = df0[df0['openT'] > pd.to_datetime(starDay)]
        df = df[df['openT'] < pd.to_datetime(endDay)]
        # df = df.sort_values(by='r{}'.format(goalT), ascending=True)
        df = df.sort_values('openT', ascending=False)
        df[r'{}MaxGet'.format(goalT)] = df['rate1'] / df['r{}'.format(goalT)]
        df = df[df['r{}'.format(goalT)] > 0.7]
        df = df[df['r{}'.format(goalT)] < goalR]
        # print(df)
        for index, row in df.iterrows():
            if row['{}MaxGet'.format(goalT)] > 2:
                df.loc[index, '{}RealGet'.format(goalT)] = 1.35
            elif 1.5 < row['{}MaxGet'.format(goalT)] <= 2:
                df.loc[index, '{}RealGet'.format(goalT)] = 0.85
            else:
                df.loc[index, '{}RealGet'.format(goalT)] = 0.48
        # print(df)
        #空df直接跳过后续验证
        try:
            df['{}cumGet'.format(goalT)] = df['{}RealGet'.format(goalT)].cumprod()
            df.reset_index(inplace=True, drop=True)
            # print(df)
            # 获得累计收益
            getR = round(df.iloc[-1]['{}cumGet'.format(goalT)], 3)
            # 计算最大回撤
            maxCumGet = 1
            for index, row in df.iterrows():
                if row['{}cumGet'.format(goalT)] > maxCumGet:
                    df.loc[index, '{}maxCumGet'.format(goalT)] = maxCumGet = row['{}cumGet'.format(goalT)]
                else:
                    df.loc[index, '{}maxCumGet'.format(goalT)] = maxCumGet
            df['{}MDD'.format(goalT)] = ((df['{}cumGet'.format(goalT)] - df['{}maxCumGet'.format(goalT)]) /
                                         df['{}maxCumGet'.format(goalT)])
            max_drawdown = round(df['{}MDD'.format(goalT)].min(), 3)
            # 计算修正卡玛比率
            kalmar2_rate = round(getR * (1 + max_drawdown), 3)
            #添加
            getR_list.append(getR)
            max_drawdown_list.append(max_drawdown)
            kalmar2_rate_list.append(kalmar2_rate)
        except:
            getR_list.append(None)
            max_drawdown_list.append(None)
            kalmar2_rate_list.append(None)
        print('{}分钟{}上限 收益{} 最大回撤{} 卡玛修正{}'.format(goalT, goalR, getR, max_drawdown, kalmar2_rate))
    return getR_list, max_drawdown_list, kalmar2_rate_list, df


def analyse_one_banker_plus(banker_code, starDay, endDay, limitR_list, limitT_list):
    df_rate = pd.DataFrame()
    df_kalmar2 = pd.DataFrame()
    df_drawdown = pd.DataFrame()
    for the_r in limitR_list:
        getR_list, max_drawdown_list, kalmar2_rate_list, dfxx = analyse_one_banker(banker_code, the_r,
                                                                                   starDay, endDay, limitT_list)
        for t_num in range(0, len(limitT_list)):
            #列表非空才添加
            df_rate.loc['goalT{}'.format(limitT_list[t_num]), 'LR{}'.format(the_r)] = getR_list[t_num]
            df_kalmar2.loc['goalT{}'.format(limitT_list[t_num]), 'LR{}'.format(the_r)] = kalmar2_rate_list[t_num]
            df_drawdown.loc['goalT{}'.format(limitT_list[t_num]), 'LR{}'.format(the_r)] = max_drawdown_list[t_num]
    print('收益表----------------------------------------------------'.format(starDay, endDay))
    print(df_rate)
    print('卡玛表----------------------------------------------------'.format(starDay, endDay))
    print(df_kalmar2)
    print('回撤表----------------------------------------------------'.format(starDay, endDay))
    print(df_drawdown)


def analyse_one_banker_plus_ultra(banker_code):
    """批量回测"""
    t2410 = '2024-10-01 00:00:00'
    t2411 = '2024-11-01 00:00:00'
    t2412 = '2024-12-01 00:00:00'
    t2501 = '2025-01-01 00:00:00'
    tEnd = '2027-01-01 00:00:00'
    if banker_code == 'banker1':
        limitT_list = [35, 40, 45, 50, 55, 60, 65, 70, 75, 80]
        limitR_list = [1, 1.05, 1.1, 1.15, 1.20, 1.25, 1.30, 1.35, 1.4, 1.45, 1.5, 1.55, 1.6, 1.65, 1.7, 1.75, 1.8]
    elif banker_code == 'banker2':
        limitT_list = [60, 65, 70, 75, 80, 85, 90, 95, 100, 105, 110, 115, 120]
        limitR_list = [1.20, 1.25, 1.30, 1.35, 1.4, 1.45, 1.5, 1.55, 1.6, 1.65, 1.7, 1.75, 1.8, 1.85, 1.9]
    elif banker_code == 'banker5':
        limitT_list = [3, 4, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90]
        limitR_list = [1.03, 1.04, 1.05, 1.1, 1.15, 1.20, 1.25, 1.30, 1.35, 1.4, 1.45, 1.5, 1.55, 1.6]
    # print('{} ~~~~~~ {} ##################################'.format(t2410, t2411))
    # analyse_one_banker_plus(banker_code, t2410, t2411, limitR_list, limitT_list)
    # print('\n{} ~~~~~~ {} ##################################'.format(t2411, t2412))
    # analyse_one_banker_plus(banker_code, t2411, t2412, limitR_list, limitT_list)
    # print('\n{} ~~~~~~ {} ##################################'.format(t2412, t2501))
    # analyse_one_banker_plus(banker_code, t2412, t2501, limitR_list, limitT_list)
    print('\n{} ~~~~~~ {} ##################################'.format(t2410, tEnd))
    analyse_one_banker_plus(banker_code, t2410, tEnd, limitR_list, limitT_list)


if __name__ == '__main__':
    # print(analyse_one_coin('banker5', 'CkujbKStPgy86L7TGgkPp4z4tbdsQwiKw4WjvaFDvaw',
    #                     [20,25,30,35,40]))
    #广谱表
    print(analyse_one_banker('banker4', 100000, '2024-10-01 00:00:00',
                             '2025-01-01 00:00:00', [1])[3])
    #细谱表
    # print(analyse_one_banker('banker2', 1.03, '2024-10-01 00:00:00',
    #                          '2027-01-01 00:00:00', [25,30,35])[3])
    #最佳参数测算
    # analyse_one_banker_plus_ultra(banker_code='banker5')
