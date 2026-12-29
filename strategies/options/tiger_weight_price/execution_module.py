import os
import pandas as pd
import requests
import time
import datetime
import threading
from queue import Queue
from account_information import stock_account_information
from get_CP import calculate_CP, spider_all_stockPrice
from order_option import option_limit_order, get_orders, cancel_orders


def buying_decision(stock_list, endDay, buyDay, gapPrice_list, level, endHour, account_number,
                    buy_limitRate, qualified_goalRate, headerMessages):
    df = calculate_CP(stock_list, endDay, buyDay, gapPrice_list, endHour, headerMessages)
    print('考察股票的CP：')
    print(df)
    qualified_stock_list = []
    # good_stock_list = []
    for index, row in df.iterrows():
        if row['CP'] < 0.9:
            qualified_stock_list.append(row['name'])
        # if row['CP'] < 0.85:
        #     good_stock_list.append(row['name'])
    qualified_stock_number = len(qualified_stock_list)
    if qualified_stock_number != 0:
        account_information = stock_account_information(account_number)
        cash = account_information['cash']
        levelCash = cash * level
        averageCash = levelCash / qualified_stock_number
        print('\n总资金{}，杠杆后资金{}，平摊额{}，平摊资金{}'.format(cash, levelCash, qualified_stock_number, averageCash))
        # 创建线程列表
        threads = []
        # 添加买入线程
        for qualified_stock in qualified_stock_list:
            p2_open = float(df[df['name'] == qualified_stock]['p2_open'])
            strike = float(df[df['name'] == qualified_stock]['Strike_p2'])
            limit_buyPrice = round(p2_open * buy_limitRate, 2)
            limit_sellPrice = round(p2_open * qualified_goalRate, 2)
            buy_number = int(averageCash / limit_buyPrice / 100)
            standard_endDay = endDay.replace('-', '')[2:]
            print('{}的p2开盘{}，strike{}，限{}买入，{}止盈，共{}手'.format(qualified_stock, p2_open, strike, limit_buyPrice,
                                                              limit_sellPrice, buy_number))
            if buy_number != 0:
                threads.append(threading.Thread(target=option_limit_order,
                                                args=(account_number, qualified_stock, standard_endDay, 'C',
                                                      strike, 'BUY', buy_number, limit_buyPrice, limit_sellPrice)))
        # 开始全部线程
        for thread in threads:
            thread.start()
        # 等多线程全部结束
        for thread in threads:
            thread.join()
    else:
        print('今日不存在CP大于0.9的股票！！！')


def monitor_one_option(stock, endDay, buyDay, strikePrice, right, endHour, headerMessages, x=Queue()):
    startT = '{} 13:00:00'.format(endDay)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = str(startT + datetime.timedelta(hours=0))
    timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'option3.skytigris.cn',
        # 'Content-Type': 'application/json',
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'X-API-Version': 'v2',
        'User-Agent': UserAgent,
        'Accept-Language': 'zh-Hans-CN;q=1, en-GB;q=0.9',
        'Authorization': Authorization
        # 'Content-Length': '2'
    }
    stock_url = r'https://option3.skytigris.cn/option/kline/{}/?expiry={}000&stri' \
                r'ke={}&right={}&skin=1&location=CHN&lang=zh_CN&deviceId=7b451fd1ca675a' \
                r'd3912057668d1a1e5b91e9ce8b&screenH=844&region=CHN&channel=modfut&vendor=AppS' \
                r'tore&screenW=390&edition=full&appVer=8.0.8.2&os=iOS&keyfrom=TigerBrokers.8.' \
                r'0.8.2.iPhone&platform=iOS&appName=TigerTradeLite&osVer=16.1.1&device_model=' \
                r'iPhone&account_id=446812&license=TBNZ&device=iPhone%2013&m' \
                r'anualRefresh=1&period=day'.format(stock, timeStamps, strikePrice, right)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    df = df[-3:]
    df = df.reset_index(drop=True)
    # print(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    df['time'] = df['time'].astype('str')
    # print(df)
    # 提取目标时间当天的开盘价
    startT = '{} {}:00:00'.format(buyDay, int(endHour) + 8)
    goal_index = df[df['time'] == startT].index.tolist()[0]
    option_open_price = df.loc[goal_index, 'open']
    maxPrice = df.loc[goal_index, 'high']
    newPrice = df.loc[goal_index, 'close']
    high_rate = round(maxPrice / option_open_price, 3)
    # print(high_rate)
    x.put([stock, high_rate, option_open_price, maxPrice, newPrice])
    # return option_open_price, maxPrice


def monitor_allOption(stock_price_data, stock_list, gapPrice_list, endDay, buyDay, endHour, headerMessages):
    q = Queue()
    threads = []
    for priceData in stock_price_data:
        stock = priceData[0]
        openPrice = priceData[1]
        stock_index = stock_list.index(stock)
        gapPrice = gapPrice_list[stock_index]
        openStrike_p2 = float("%.1f" % (openPrice - openPrice % gapPrice)) + 2 * gapPrice
        threads.append(threading.Thread(target=monitor_one_option, args=(stock, endDay, buyDay, openStrike_p2, 'call',
                                                                         endHour, headerMessages, q)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_price_data)):
        result.append(q.get())
    return result


def selling_monitor(account_number, stock_list, gapPrice_list, endDay,
                    buyDay, endHour, qualified_goalRate, headerMessages):
    df, monitor_list = get_orders(account_number)
    if monitor_list:
        stop_monitor = 'n'
        stock_price_data = spider_all_stockPrice(monitor_list, buyDay, headerMessages)
        # print(stock_price_data)
        highRate_list = monitor_allOption(stock_price_data, stock_list, gapPrice_list, endDay, buyDay, endHour,
                                          headerMessages)
        print('余有买单的股票监听表：')
        df_rate = pd.DataFrame(highRate_list)
        df_rate.rename(columns={0: 'name', 1: 'rate', 2: 'open', 3: 'high', 4: 'newPrice'}, inplace=True)
        print(df_rate)
        stopBuy_list = []
        for highRate in highRate_list:
            if highRate[1] >= qualified_goalRate:
                stopBuy_list.append(highRate[0])
        stopBuy_IDList = []
        for index, row in df.iterrows():
            if row['name'] in stopBuy_list:
                print('撤销{}买单!!!!!!'.format(row['name']))
                stopBuy_IDList.append(row['id'])
            else:
                print('继续监听{}买单......'.format(row['name']))
        threads = []
        if len(stopBuy_IDList) != 0:
            for cancelId in stopBuy_IDList:
                threads.append(threading.Thread(target=cancel_orders, args=(account_number, cancelId)))
            # 开始全部线程
            for thread in threads:
                thread.start()
            # 等多线程全部结束
            for thread in threads:
                thread.join()
    else:
        stop_monitor = 'y'
    return stop_monitor


if __name__ == '__main__':
    # the_stock_open_list = [410.35, 304.9, 211.755]  # 临时使用
    # test_q = Queue()
    the_account_number = 20200114180859493
    the_endHour = 5
    the_buyDay = '2023-02-27'
    the_endDay = '2023-03-03'
    the_level = 0.7
    the_buy_limitRate = 1.2
    the_qualified_goalRate = 1.5
    # the_stock_list = ['SPY', 'QQQ', 'AMZN', 'GOOGL', 'NVDA', 'MSFT', 'TSLA', 'META']
    # the_gapPrice_list = [1, 1, 1, 1, 2.5, 2.5, 2.5, 2.5]
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlUzUXdHazdTNmZKUkJpTGtzcEdic3hudUV1Yml6dSIsImlzcyI6IkdMT0JBTCJ9.VFD-DNpWBliHGzpklhanx8ZXSBXcjX6Hzv5VgJ1ZzgebXbcd4uiHM38szKrA0aciSB_DVuFWVt6fW0OZu_fcig'
                          ]
    buying_decision(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_level, '5',
                    the_account_number, the_buy_limitRate, the_qualified_goalRate, the_headerMessages)
    # monitor_one_option('SPY', the_endDay, the_buyDay, 400.0, 'call', '5', the_headerMessages)
    # monitor_one_stockOption('SPY', the_endDay, the_buyDay, 400.0, 'call', '5', the_headerMessages)
    # monitor_allOption([['SPY', 401.66], ['META', 172.0]], the_stock_list, the_gapPrice_list, the_endDay, the_buyDay,
    #                   the_endHour, the_headerMessages)
    # selling_monitor(the_account_number, the_stock_list, the_gapPrice_list, the_endDay,
    #                 the_buyDay, the_endHour, the_qualified_goalRate, the_headerMessages)
    # monitor_one_option('SPY', the_endDay, the_buyDay, 403.0, 'call', '5', the_headerMessages)
