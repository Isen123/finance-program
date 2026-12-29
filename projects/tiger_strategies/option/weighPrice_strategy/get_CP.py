import os
import pandas as pd
import requests
import time
import datetime
import urllib3
import threading
from queue import Queue

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def spider_one_stockPrice(stock, buyDay, headerMessages, q):
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'hq2.skytigris.cn',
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
    stock_url = r'https://hq2.skytigris.cn/stock_info/candle_stick/day/{}?skin=1&locatio' \
                r'n=CHN&lang=zh_CN&deviceId=YOUR_DEVICE_ID&scree' \
                r'nH=844&region=CHN&channel=modfut&vendor=AppStore&screenW=390&edition=full' \
                r'&appVer=8.0.8.2&os=iOS&keyfrom=TigerBrokers.8.0.8.2.iPhone&platform=iOS&a' \
                r'ppName=TigerTradeLite&osVer=16.1.1&device_model=iPhone&account_id=446812&' \
                r'license=TBNZ&device=iPhone%2013&limit=3&manu' \
                r'alRefresh=1&right=br&symbol={}'.format(stock, stock)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    # print(df)
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        newTime = newTime[:10]  # 去除小时后单位
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    # print(df)
    # 提取目标时间当天的开盘价
    goal_index = df[df['time'] == buyDay].index.tolist()[0]
    stock_open_price = df.loc[goal_index, 'open']
    # print(df)
    q.put([stock, stock_open_price])
    # return stock_open_price


def spider_all_stockPrice(stock_list, buyDay, headerMessages):
    q = Queue()
    threads = []
    for stock in stock_list:
        # thx = threading.Thread(target=spider_one_stockPrice, args=(stock, buyDay, headerMessages, q))
        # thx.start()
        # threads.append(thx)
        threads.append(threading.Thread(target=spider_one_stockPrice, args=(stock, buyDay, headerMessages, q)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_list)):
        result.append(q.get())
    return result


def spider_one_option(stock, endDay, buyDay, strikePrice, right, endHour, NX, headerMessages, x=Queue()):
    while True:
        try:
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
            x.put({'{}'.format(NX): [option_open_price, maxPrice]})
            t = str(pd.datetime.now())[:19]
            print('{}获取{}的{}开盘价：{}'.format(t, stock, NX, option_open_price))
            break
        except:
            t = str(pd.datetime.now())[:19]
            print('{}获取{}的{}开盘价出错!!!!!!'.format(t, stock, NX))
            time.sleep(1)


def spider_one_stockOption(stock, endDay, buyDay, stock_open_price, gapPrice, endHour, headerMessages, y):
    # 经验性直接加减算法（稳定性高）
    openStrike_p2 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) + 2 * gapPrice
    openStrike_p3 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) + 3 * gapPrice
    openStrike_n2 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) - 1 * gapPrice
    openStrike_n3 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) - 2 * gapPrice
    strike_list = [openStrike_p2, openStrike_p3, openStrike_n2, openStrike_n3]
    x = Queue()
    threads = []
    for strikePrice in strike_list:
        if strike_list.index(strikePrice) == 0:
            threads.append(threading.Thread(target=spider_one_option, args=(stock, endDay, buyDay, strikePrice, 'call',
                                                                            endHour, 'p2', headerMessages, x)))
        elif strike_list.index(strikePrice) == 1:
            threads.append(threading.Thread(target=spider_one_option, args=(stock, endDay, buyDay, strikePrice, 'call',
                                                                            endHour, 'p3', headerMessages, x)))
        elif strike_list.index(strikePrice) == 2:
            threads.append(threading.Thread(target=spider_one_option, args=(stock, endDay, buyDay, strikePrice, 'put',
                                                                            endHour, 'n2', headerMessages, x)))
        elif strike_list.index(strikePrice) == 3:
            threads.append(threading.Thread(target=spider_one_option, args=(stock, endDay, buyDay, strikePrice, 'put',
                                                                            endHour, 'n3', headerMessages, x)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(strike_list)):
        result.append(x.get())
    # print(result)
    y.put({stock: result})


def spider_all_stockOption(stock_list, endDay, buyDay, stock_open_list, gapPrice_list, endHour, headerMessages):
    y = Queue()
    threads = []
    for i in range(len(stock_list)):
        threads.append(threading.Thread(target=spider_one_stockOption,
                                        args=(stock_list[i], endDay, buyDay, stock_open_list[i],
                                              gapPrice_list[i], endHour, headerMessages, y)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_list)):
        result.append(y.get())
    # print(result)
    return result


def calculate_CP(stock_list, endDay, buyDay, gapPrice_list, endHour, headerMessages):
    # 列出原始dataframe
    df = pd.DataFrame({'name': stock_list, 'gapPrice': gapPrice_list})
    df = df.rename(columns={0: 'name', 1: 'gapPrice'})
    # 计算开盘价dataframe
    stock_open_dates = spider_all_stockPrice(stock_list, buyDay, headerMessages)
    df_open = pd.DataFrame(stock_open_dates)
    df_open = df_open.rename(columns={0: 'name', 1: 'open'})
    # 合并前2个dataframe
    df = pd.merge(df, df_open, on='name')
    # print(df)
    # 计算期权dataframe
    stock_open_list = list(df['open'])
    stock_option_dates = spider_all_stockOption(stock_list, endDay, buyDay, stock_open_list,
                                                gapPrice_list, endHour, headerMessages)
    # print('期权数据：', stock_option_dates)
    for i in range(len(stock_list)):
        key_stock = str(list(stock_option_dates[i].keys())[0])
        option_situ = stock_option_dates[i][key_stock]
        for n in range(4):
            NX_key = str(list(option_situ[n].keys())[0])
            goal_index = df[df['name'] == key_stock].index.tolist()[0]
            if NX_key == 'p2':
                df.loc[goal_index, 'p2_open'] = option_situ[n][NX_key][0]
                df.loc[goal_index, 'p2_high'] = option_situ[n][NX_key][1]
            elif NX_key == 'p3':
                df.loc[goal_index, 'p3_open'] = option_situ[n][NX_key][0]
                df.loc[goal_index, 'p3_high'] = option_situ[n][NX_key][1]
            elif NX_key == 'n2':
                df.loc[goal_index, 'n2_open'] = option_situ[n][NX_key][0]
                df.loc[goal_index, 'n2_high'] = option_situ[n][NX_key][1]
            elif NX_key == 'n3':
                df.loc[goal_index, 'n3_open'] = option_situ[n][NX_key][0]
                df.loc[goal_index, 'n3_high'] = option_situ[n][NX_key][1]
    # 计算加权价
    for index, row in df.iterrows():
        df.loc[index, 'Strike_p2'] = row['open'] - row['open'] % row['gapPrice'] + 2 * row['gapPrice']
    for index, row in df.iterrows():
        df.loc[index, 'percent'] = (row['open'] + 2 * row['gapPrice'] - row['Strike_p2']) / row['gapPrice']
    for index, row in df.iterrows():
        df.loc[index, 'call_weigh'] = round(row['p3_open'] * row['percent'] + row['p2_open'] * (1 - row['percent']), 3)
        df.loc[index, 'put_weigh'] = round(row['n2_open'] * row['percent'] + row['n3_open'] * (1 - row['percent']), 3)
    df['CP'] = df['call_weigh'] / df['put_weigh']
    # print(df)
    return df


if __name__ == '__main__':
    # the_stock_open_list = [410.35, 304.9, 211.755]  # 临时使用
    test_q = Queue()
    the_account_number = 20200114180859493
    the_endHour = 5
    the_buyDay = '2023-03-10'
    the_endDay = '2023-03-10'
    # the_stock_list = ['SPY', 'QQQ', 'AMZN', 'GOOGL', 'NVDA', 'MSFT', 'TSLA', 'META']
    # the_gapPrice_list = [1, 1, 1, 1, 2.5, 2.5, 2.5, 2.5]
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlUzUXdHazdTNmZKUkJpTGtzcEdic3hudUV1Yml6dSIsImlzcyI6IkdMT0JBTCJ9.VFD-DNpWBliHGzpklhanx8ZXSBXcjX6Hzv5VgJ1ZzgebXbcd4uiHM38szKrA0aciSB_DVuFWVt6fW0OZu_fcig'
                          ]
    # spider_one_stockPrice('SPY', the_buyDay, the_headerMessages,test_q)
    m=spider_all_stockPrice(the_stock_list, the_buyDay, the_headerMessages)
    print(m)

    # spider_one_stockOption('AMZN', the_endDay, the_buyDay, 95, 1, '5', the_headerMessages, test_q)
    # spider_all_stockOption(the_stock_list, the_endDay, the_buyDay, the_stock_open_list, the_gapPrice_list, '5',
    #                        the_headerMessages)
    # spider_all_stockPrice(change_rate_list, gapPrice_list, the_endDay, the_buyDay, the_headerMessages, the_endHour)
    # df = calculate_CP(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_endHour, the_headerMessages)
    # print(df)
    # print('time', end - start)
