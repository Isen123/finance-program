import pandas as pd
import urllib3
from stock.tencent_stock_1d import get_stock_day_tencent

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def analyse_one_stock(buy_day, stock):
    df, cn_name = get_stock_day_tencent(stock)
    # print(cn_name)
    # print(df)
    buy_index = df[df['time'] == buy_day].index[0]
    buy_day_open = float(df.loc[buy_index]['open'])
    buy_day_close = float(df.loc[buy_index]['close'])
    yesterday_close = float(df.loc[buy_index - 1]['close'])
    try:
        tomorrow_open = float(df.loc[buy_index + 1]['open'])
    except:
        tomorrow_open = 0
    # print(buy_day_open, buy_day_close, tomorrow_open, yesterday_close)
    t1_get = round((tomorrow_open / buy_day_open - 1) * 100, 3)
    t0_get = round((buy_day_close / buy_day_open - 1) * 100, 3)
    open_rate = round((buy_day_open / yesterday_close - 1) * 100, 3)
    # print(t1_get, t0_get, open_rate)
    return t1_get, t0_get, open_rate, cn_name


def analyse_all(strategy_name, single_filter, all_filter):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\dzh\stock_strat'
                     r'egise\factor_selection\data\{}'.format(strategy_name))
    # print(df)
    for index, row in df.iterrows():
        buy_day = row['time']
        try:
            stock_list = row['stock_list'].split(',')
        except:
            stock_list = []
        # print(stock_list)
        t1_get_list = []
        t0_get_list = []
        open_rate_list = []
        suc_name = []
        fail_name = []
        if stock_list:
            for stock in stock_list:
                t1_get, t0_get, open_rate, cn_name = analyse_one_stock(buy_day, stock)
                open_rate_list.append(open_rate)
                #开盘跳涨3%以上排除
                if open_rate >= single_filter:
                    fail_name.append([cn_name, open_rate, t1_get])
                else:
                    t0_get_list.append(t0_get)
                    t1_get_list.append(t1_get)
                    suc_name.append([cn_name, open_rate, t1_get])
        # print(t1_get_list, t0_get_list, suc_name, fail_name)
        #打印每日买入------------------------------------------------------------------------------------
        # print('{}买：{}， 未买：{}'.format(buy_day, suc_name, fail_name))
        if t1_get_list:
            df.loc[index, 't1'] = sum(t1_get_list) / len(t1_get_list)
            df.loc[index, 't0'] = sum(t0_get_list) / len(t0_get_list)
        try:
            df.loc[index, 'average_op'] = sum(open_rate_list) / len(open_rate_list)
        except:
            pass
    del df['stock_list']
    # df['t1_all'] = (df['t1'] / 100 + 1).cumprod()
    # df['t0_all'] = (df['t0'] / 100 + 1).cumprod()
    for index, row in df.iterrows():
        if row['average_op'] >= all_filter:
            df.loc[index, 't1_filter'] = 0
            df.loc[index, 't0_filter'] = 0
        else:
            df.loc[index, 't1_filter'] = df.loc[index, 't1']
            df.loc[index, 't0_filter'] = df.loc[index, 't0']

    df['t1_all_filter'] = (df['t1_filter'] / 100 + 1).cumprod()
    df['t0_all_filter'] = (df['t0_filter'] / 100 + 1).cumprod()
    print('strategy:{}, sin_f:{}, all_f:{}'.format(strategy_name, single_filter, all_filter))
    print(df)
    # df1 = df.dropna()
    # print(df1)
    # t1_rate = df1.iloc[-1]['t1_all_filter']
    # t0_rate = df1.iloc[-1]['t0_all_filter']
    # print(t1_rate, t0_rate)


if __name__ == '__main__':
    # analyse_one_stock('2024-10-23', "600458")
    single_filter_list = [100, 5, 3]
    all_filter_list = [100, 5, 3]
    strategy_list = ['factor_selection', 'hot_money']

    for al in all_filter_list:
        for sin in single_filter_list:
            for stra in strategy_list:
                analyse_all(stra, sin, al)
