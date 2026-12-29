import pandas as pd
import threading
from copy import deepcopy
from basic_tools_FUTU.account_information import get_account_information, get_orders
from basic_tools_FUTU.order_option import cancel_order


def createDF_module(account, trd_ctx, df_qualified, level, REAL):
    print('合格df：')
    print(df_qualified)
    df_monitorHigh = deepcopy(df_qualified)
    df_buy = deepcopy(df_qualified)
    df_account_information = get_account_information(account, trd_ctx, REAL)
    # print(df_account_information)
    cash = df_account_information.loc[0, 'cash']
    goal_stock_num = df_buy.shape[0]
    averageCash = cash * level / goal_stock_num
    # print(averageCash)
    df_buy['buy_num'] = averageCash / df_buy['p2_open'] / 100
    for index, row in df_buy.iterrows():
        df_buy.loc[index, 'buy_num'] = int(row['buy_num'])
    # print(df_buy)
    return df_buy, df_monitorHigh


def monitor_high_module(df_monitorHigh, endDay, buyDay, endHour, headerMessages):
    """本模块负责多线程测算高监df中p2的high"""
    stock_list = list(df_monitorHigh['name'])
    gapPrice_list = list(df_monitorHigh['gapPrice'])
    openPrice_list = list(df_monitorHigh['open'])
    stock_price_data = []
    for i in range(len(stock_list)):
        stock_price_data.append([stock_list[i], openPrice_list[i]])
    # print(stock_price_data, change_rate_list)
    # # 创建一个临时df_goalRate
    # df_goalRate = deepcopy(df_monitorHigh)
    # del df_goalRate['open'], df_goalRate['CP'], df_goalRate['gapPrice']
    # df_p2 = df_p2.merge(df_goalRate, on=['name'])
    # 将df_p2合并入高监df
    df_p2 = monitor_allOptionP2(stock_price_data, stock_list, gapPrice_list, endDay, buyDay, endHour, headerMessages)
    del df_p2['open'], df_p2['high'], df_p2['newPrice']
    df_monitorHigh = df_monitorHigh.merge(df_p2, on=['name'])
    overHigh_list = []
    print('高监完成，高监df：')
    print(df_monitorHigh)
    for index, row in df_monitorHigh.iterrows():
        if row['high_rate'] >= row['goalRate']:
            overHigh_list.append(row['name'])
    return overHigh_list


def del_highDF_module(df_monitorHigh, df_buy, overHigh_list):
    for del_stock in overHigh_list:
        df_monitorHigh = df_monitorHigh[~df_monitorHigh.isin([del_stock])].dropna(axis=0)
        df_buy = df_buy[~df_buy.isin([del_stock])].dropna(axis=0)
    return df_monitorHigh, df_buy


def cancel_highOrder(overHigh_list, trd_ctx, account, REAL):
    df_orders = get_orders(account, trd_ctx, REAL)
    print(df_orders)
    # 将需要撤单的ID整合
    cancelID_list = []
    for index, row in df_orders.iterrows():
        stock_code = row['stock_name']
        x = 0
        for word in stock_code:
            if word.isdigit():
                break
            x += 1
        stock_name = stock_code[:x]
        if stock_name in overHigh_list and row['trd_side'] == 'BUY':
            cancelID_list.append(row['order_id'])
    # print(cancelID_list)
    if cancelID_list:
        # q = Queue()
        threads = []
        for ID in cancelID_list:
            threads.append(threading.Thread(target=cancel_order, args=(account, trd_ctx, ID, REAL)))
        # 开始全部线程
        for thread in threads:
            thread.start()
        # 等多线程全部结束
        for thread in threads:
            thread.join()
        print('已完成撤销过高点p2！')
    else:
        print('无需撤单p2')


def order_module(account, trd_ctx, df_buy, endDay, REAL):
    print('下单df：')
    print(df_buy)
    threads = []
    for index, row in df_buy.iterrows():
        if row['buy_num'] <= 600:
            now_buy_num = row['buy_num']
            df_buy.loc[index, 'buy_num'] = 0
        else:
            now_buy_num = 600
            df_buy.loc[index, 'buy_num'] = row['buy_num'] - 600
        # threads.append(threading.Thread(target=option_limit_order,
        #                                 args=(account, trd_ctx, row['name'], endDay, row['Strike_p2'],
        #                                       "BUY", now_buy_num, row['p2_open']*1.1, REAL)))
    df_buy = df_buy[df_buy.loc[:] != 0].dropna()
    print(df_buy)

    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    return df_buy


def buyCancel_thread(account, trd_ctx, df_monitorHigh, df_buy, endDay, buyDay, endHour, headerMessages, REAL):
    # 高监模块
    overHigh_list = monitor_high_module(df_monitorHigh, endDay, buyDay, endHour, headerMessages)
    if overHigh_list:
        print('已有{}过高点'.format(overHigh_list))
        # 删除过高点模块
        df_monitorHigh, df_buy = del_highDF_module(df_monitorHigh, df_buy, overHigh_list)
        print('删除高点后高监df：')
        print(df_monitorHigh)
        # 过高点p2买单检测模块
        cancel_highOrder(overHigh_list, trd_ctx, account, REAL)
        # 买入模块
        order_module(account, trd_ctx, df_buy, endDay, REAL)


if __name__ == '__main__':
    # the_stock_open_list = [410.35, 304.9, 211.755]  # 临时使用
    # test_q = Queue()
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-03-10'
    the_endDay = '2023-03-17'
    the_level = 0.7
    the_buy_limitRate = 1.2
    the_qualified_goalRate = 1.5
    # the_stock_list = ['SPY', 'QQQ', 'AMZN', 'GOOGL', 'NVDA', 'MSFT', 'TSLA', 'META']
    # the_gapPrice_list = [1, 1, 1, 1, 2.5, 2.5, 2.5, 2.5]
    the_stock_list = ['SPY', 'QQQ', 'MSFT']
    the_gapPrice_list = [1, 1, 2.5]
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlUzUXdHazdTNmZKUkJpTGtzcEdic3hudUV1Yml6dSIsImlzcyI6IkdMT0JBTCJ9.VFD-DNpWBliHGzpklhanx8ZXSBXcjX6Hzv5VgJ1ZzgebXbcd4uiHM38szKrA0aciSB_DVuFWVt6fW0OZu_fcig'
                          ]
    start_module(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_endHour, the_headerMessages)
