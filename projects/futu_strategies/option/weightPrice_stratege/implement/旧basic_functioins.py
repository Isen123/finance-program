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
pd.set_option('display.max_rows', 5)


# def getStockTrades_part(stock, goal_index, buyDay):
#     headers = {
#         'Host': 'proxy.finance.qq.com',
#         'Accept': '*/*',
#         'Connection': 'keep-alive',
#         'User-Agent': 'QQStock/10.8.0 (iPad; iOS 16.3.1; Scale/2.00)',
#         'Accept-Language': 'zh-Hans-CN;q=1, en-GB;q=0.9',
#         'Referer': 'http: // zixuanguapp.finance.qq.com',
#         'Accept - Encoding': 'gzip, deflate'}
#     stock_url = r'https://proxy.finance.qq.com/cgi/cgi-bin/detail/' \
#                 r'all?code=us{}&start={}&count=100&direction=old' \
#                 r'iJrd0zwPdoErIohj8LcDLo&fskey=v0ba82b082164314021ffae3fef4df65&appid=wxcbc3ab3807acb685&' \
#                 r'access_token=&buildType=store&check=11&_idfa=&l' \
#                 r'ang=zh_HK&_ui=YOUR_ID'.format(stock, goal_index)
#     new_coin_1h = requests.get(stock_url, headers=headers, verify=False).json()
#     new_coin_1h = new_coin_1h['new_coin_1h']['details']
#     new_coin_1h = list(reversed(new_coin_1h))
#     # print(new_coin_1h)
#     df = pd.DataFrame()
#     list_index = 0
#     for i in new_coin_1h:
#         df.loc[list_index, 'time'] = i.split('/')[1]
#         df.loc[list_index, 'price'] = i.split('/')[2]
#         df.loc[list_index, 'volume'] = i.split('/')[4]
#         list_index += 1
#     for index, row in df.iterrows():
#         df.loc[index, 'time'] = buyDay + ' ' + row['time']
#     # print(df)
#     return df


# def spider_one_stockPrice(stock, buyDay, endHour, q=Queue()):
#     endT = '{} {}:31:00'.format(buyDay, endHour + 5)
#     endT = datetime.datetime.strptime(endT, "%Y-%m-%d %H:%M:%S")
#     print('爬取{}的开盘一分钟：'.format(stock))
#     data_index = 100
#     df = pd.DataFrame()
#     while True:
#         dfx = getStockTrades_part(stock, data_index, buyDay)
#         # print('片段：')
#         # print(dfx)
#         df = df.append(dfx)
#         # print('合成段：')
#         # print(df)
#         data_index += 100
#         lastT = df.iloc[-1]['time']
#         lastT = datetime.datetime.strptime(lastT, "%Y-%m-%d %H:%M:%S")
#         if lastT >= endT:
#             break
#     df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
#     df = df[endT > df['time']]
#     df = df.reset_index(inplace=False, drop=True)
#     df['time'] = df['time'] + datetime.timedelta(hours=12)
#     df = df.astype({'volume': 'int64', 'price': 'float64'})
#     df['amount'] = df['volume'] * df['price']
#     df['total_amount'] = df['amount'].cumsum()
#     df['total_volume'] = df['volume'].cumsum()
#     ave = round(df.iloc[-1]['total_amount'] / df.iloc[-1]['total_volume'], 5)
#     q.put([stock, ave])
#     # print(df)
#     print('{}开盘一分钟均价：{}'.format(stock, ave))
#     # return df


# def spider_all_stockPrice(change_rate_list, buyDay, endHour):
#     q = Queue()
#     threads = []
#     for stock in change_rate_list:
#         # thx = threading.Thread(target=spider_one_stockPrice, args=(stock, buyDay,endHour, q))
#         # thx.start()
#         # threads.append(thx)
#         threads.append(threading.Thread(target=spider_one_stockPrice, args=(stock, buyDay, endHour, q)))
#     # 开始全部线程
#     for thread in threads:
#         thread.start()
#     # 等多线程全部结束
#     for thread in threads:
#         thread.join()
#     result = []
#     for i in range(len(change_rate_list)):
#         result.append(q.get())
#     print(result)
#     return result


# def spider_one_optionTrades(stock, endDay, buyDay, strikePrice, right, endHour, NX, headerMessages, x=Queue()):
#     # startT = '{} {}:00:00'.format(endDay, int(endHour) + 8)
#     # startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
#     # endT = str(startT + datetime.timedelta(hours=0))
#     # timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
#     # timeStamps = int(time.mktime(timeArrays))
#     # UserAgent = headerMessages[0]
#     # Authorization = headerMessages[1]
#     # headers = {
#     #     'Host': 'option3.skytigris.cn',
#     #     # 'Content-Type': 'application/json',
#     #     'Accept': '*/*',
#     #     'Accept-Encoding': 'gzip, deflate, br',
#     #     'Connection': 'keep-alive',
#     #     'X-API-Version': 'v2',
#     #     'User-Agent': UserAgent,
#     #     'Accept-Language': 'zh-Hans-CN;q=1, en-GB;q=0.9',
#     #     'Authorization': Authorization
#     #     # 'Content-Length': '2'
#     # }
#     # stock_url = r'https://option3.skytigris.cn/option/kline/{}/?expiry={}000&stri' \
#     #             r'ke={}&right={}&skin=1&location=CHN&lang=zh_CN&deviceId=7b451fd1ca675a' \
#     #             r'd3912057668d1a1e5b91e9ce8b&screenH=844&region=CHN&channel=modfut&vendor=AppS' \
#     #             r'tore&screenW=390&edition=full&appVer=8.0.8.2&os=iOS&keyfrom=TigerBrokers.8.' \
#     #             r'0.8.2.iPhone&platform=iOS&appName=TigerTradeLite&osVer=16.1.1&device_model=' \
#     #             r'iPhone&account_id=446812&license=TBNZ&device=iPhone%2013&m' \
#     #             r'anualRefresh=1&period=day'.format(stock, timeStamps, strikePrice, right)
#     # new_coin_1h = requests.get(stock_url, headers=headers, verify=False).json()
#     # df = new_coin_1h['items']
#     # df = pd.DataFrame(df)
#     # df = df[-3:]
#     # df = df.reset_index(drop=True)
#     # '''整理df,将时间戳转化为时间格式'''
#     # newTimeList0 = []
#     # for index, row in df.iterrows():
#     #     timeStamp = int(str(row['time'])[:10])
#     #     timeArray = time.localtime(timeStamp)
#     #     otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
#     #     otherStyleTime = str(otherStyleTime)[:-2]
#     #     newTime = '{}00'.format(otherStyleTime)
#     #     newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
#     # df_newTime = pd.DataFrame(newTimeList0)
#     # df = pd.concat([df, df_newTime], axis=1)
#     # del df['time']
#     # df.rename(columns={0: 'time'}, inplace=True)
#     # df['time'] = df['time'].astype('str')
#     # # print(df)
#     # # 提取目标时间当天的开盘价
#     # startT = '{} {}:00:00'.format(buyDay, int(endHour) + 8)
#     # goal_index = df[df['time'] == startT].index.tolist()[0]
#     startT0 = '{} {}:00:00'.format(endDay, int(endHour) + 8)
#     timeArrays = time.strptime(startT0, "%Y-%m-%d %H:%M:%S")
#     timeStamps = int(time.mktime(timeArrays))
#     UserAgent = headerMessages[0]
#     Authorization = headerMessages[1]
#     startT = datetime.datetime.strptime(startT0, "%Y-%m-%d %H:%M:%S")
#     startT = startT + datetime.timedelta(hours=9.5)
#     endT = startT + datetime.timedelta(minutes=1)
#     # print(startT,endT)
#     print('正在获取{}的{}-{}的trades数据...'.format(stock, strikePrice, right))
#     '''版本更新后有User-Agent，Authorization两项需更新！！！！！！！！'''
#     headers = {
#         'Host': 'option1.skytigris.cn',
#         # 'Content-Type': 'application/json',
#         'Accept': '*/*',
#         'Accept-Encoding': 'gzip, deflate, br',
#         'Connection': 'keep-alive',
#         'X-API-Version': 'v2',
#         'User-Agent': UserAgent,
#         'Accept-Language': 'zh-Hans-CN;q=1, en-GB;q=0.9',
#         'Authorization': Authorization
#         # 'Content-Length': '2'
#     }
#     url = r'https://option1.skytigris.cn/option/quote/{}/?skin=1&location=CHN&lang=zh_CN&deviceId=a' \
#           r'YOUR_ID&screenH=667&region=CHN&channel=modfut&vendor=AppS' \
#           r'tore&screenW=375&edition=full&appVer=8.1.2.0&os=iOS&keyfrom=TigerBrokers.8.1.2.0.iPhone&pl' \
#           r'atform=iOS&appName=TigerTradeLite&osVer=16.3.1&device_model=iPad&account_id=446812&license' \
#           r'=TBNZ&device=iPad%20Pro%2011-inch%203rd-gen%20(WiFi)&addInterestTarget=1&expiry={}000&nee' \
#           r'dFutQuote=1&right={}&strike={}'.format(stock, timeStamps, right, strikePrice)
#     new_coin_1h = requests.get(url, headers=headers, verify=False).json()
#     # print(new_coin_1h)
#     df = new_coin_1h['trades']
#     df = pd.DataFrame(df)
#     # df只取前10%
#     long = int(df.shape[0] * 1)
#     df = df[:long]
#     '''整理df,将时间戳转化为时间格式'''
#     newTimeList0 = []
#     for index, row in df.iterrows():
#         timeStamp = int(str(row['time'])[:10])
#         timeArray = time.localtime(timeStamp)
#         otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
#         # 将转化好的时间装进一个列表里
#         newTimeList0.append(otherStyleTime)
#     # 将时间列表融合进dataframe
#     df_newTime = pd.DataFrame(newTimeList0)
#     df = pd.concat([df, df_newTime], axis=1)
#     # print(stock, endDay, buyDay, strikePrice, right)
#     del df['time']
#     df.rename(columns={0: 'time'}, inplace=True)
#     '''去除盘后交易时间'''
#     df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
#     df = df[endT > df['time']]
#     df['amount'] = df['volume'] * df['price']
#     df['total_amount'] = df['amount'].cumsum()
#     df['total_volume'] = df['volume'].cumsum()
#     option_ave = round(df.iloc[-1]['total_amount'] / df.iloc[-1]['total_volume'], 5)
#     print(df)
#     print(option_ave)
#     x.put({'{}'.format(NX): [option_ave]})
#     # t = str(pd.datetime.now())[:19]
#     # print('{}获取{}的{}开盘价：{}'.format(t, stock, NX, option_open_price))


# def spider_one_stockOption(stock, endDay, buyDay, stock_open_price, gapPrice, endHour, headerMessages, y=Queue()):
#     # 经验性直接加减算法（稳定性高）
#     openStrike_p2 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) + 2 * gapPrice
#     openStrike_p3 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) + 3 * gapPrice
#     openStrike_n2 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) - 1 * gapPrice
#     openStrike_n3 = float("%.1f" % (stock_open_price - stock_open_price % gapPrice)) - 2 * gapPrice
#     strike_list = [openStrike_p2, openStrike_p3, openStrike_n2, openStrike_n3]
#     x = Queue()
#     threads = []
#     for strikePrice in strike_list:
#         if strike_list.index(strikePrice) == 0:
#             threads.append(
#                 threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, buyDay, strikePrice, 'call',
#                                                                        endHour, 'p2', headerMessages, x)))
#         elif strike_list.index(strikePrice) == 1:
#             threads.append(
#                 threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, buyDay, strikePrice, 'call',
#                                                                        endHour, 'p3', headerMessages, x)))
#         elif strike_list.index(strikePrice) == 2:
#             threads.append(
#                 threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, buyDay, strikePrice, 'put',
#                                                                        endHour, 'n2', headerMessages, x)))
#         elif strike_list.index(strikePrice) == 3:
#             threads.append(
#                 threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, buyDay, strikePrice, 'put',
#                                                                        endHour, 'n3', headerMessages, x)))
#     # 开始全部线程
#     for thread in threads:
#         thread.start()
#     # 等多线程全部结束
#     for thread in threads:
#         thread.join()
#     result = []
#     for i in range(len(strike_list)):
#         result.append(x.get())
#     print(result)
#     y.put({stock: result})


# def spider_all_stockOption(change_rate_list, endDay, buyDay, stock_open_list, gapPrice_list, endHour, headerMessages):
#     y = Queue()
#     threads = []
#     for i in range(len(change_rate_list)):
#         threads.append(threading.Thread(target=spider_one_stockOption,
#                                         args=(change_rate_list[i], endDay, buyDay, stock_open_list[i],
#                                               gapPrice_list[i], endHour, headerMessages, y)))
#     # 开始全部线程
#     for thread in threads:
#         thread.start()
#     # 等多线程全部结束
#     for thread in threads:
#         thread.join()
#     result = []
#     for i in range(len(change_rate_list)):
#         result.append(y.get())
#     # print(result)
#     return result


# def calculate_CP(change_rate_list, endDay, buyDay, gapPrice_list, endHour, headerMessages):
#     # 列出原始dataframe
#     df = pd.DataFrame({'name': change_rate_list, 'gapPrice': gapPrice_list})
#     df = df.rename(columns={0: 'name', 1: 'gapPrice'})
#     # 计算开盘价dataframe
#     stock_open_dates = spider_all_stockPrice(change_rate_list, buyDay, endHour)
#     df_open = pd.DataFrame(stock_open_dates)
#     df_open = df_open.rename(columns={0: 'name', 1: 'open'})
#     # 合并前2个dataframe
#     df = pd.merge(df, df_open, on='name')
#     # print(df)
#     # 计算期权dataframe
#     stock_open_list = list(df['open'])
#     stock_option_dates = spider_all_stockOption(change_rate_list, endDay, buyDay, stock_open_list,
#                                                 gapPrice_list, endHour, headerMessages)
#     # print('期权数据：', stock_option_dates)
#     for i in range(len(change_rate_list)):
#         key_stock = str(list(stock_option_dates[i].keys())[0])
#         option_situ = stock_option_dates[i][key_stock]
#         for n in range(4):
#             NX_key = str(list(option_situ[n].keys())[0])
#             goal_index = df[df['name'] == key_stock].index.tolist()[0]
#             if NX_key == 'p2':
#                 df.loc[goal_index, 'p2_open'] = option_situ[n][NX_key][0]
#                 df.loc[goal_index, 'p2_high'] = option_situ[n][NX_key][1]
#             elif NX_key == 'p3':
#                 df.loc[goal_index, 'p3_open'] = option_situ[n][NX_key][0]
#                 df.loc[goal_index, 'p3_high'] = option_situ[n][NX_key][1]
#             elif NX_key == 'n2':
#                 df.loc[goal_index, 'n2_open'] = option_situ[n][NX_key][0]
#                 df.loc[goal_index, 'n2_high'] = option_situ[n][NX_key][1]
#             elif NX_key == 'n3':
#                 df.loc[goal_index, 'n3_open'] = option_situ[n][NX_key][0]
#                 df.loc[goal_index, 'n3_high'] = option_situ[n][NX_key][1]
#     # 计算加权价
#     for index, row in df.iterrows():
#         df.loc[index, 'Strike_p2'] = row['open'] - row['open'] % row['gapPrice'] + 2 * row['gapPrice']
#     for index, row in df.iterrows():
#         df.loc[index, 'percent'] = (row['open'] + 2 * row['gapPrice'] - row['Strike_p2']) / row['gapPrice']
#     for index, row in df.iterrows():
#         df.loc[index, 'call_weigh'] = round(row['p3_open'] * row['percent'] + row['p2_open'] * (1 - row['percent']), 3)
#         df.loc[index, 'put_weigh'] = round(row['n2_open'] * row['percent'] + row['n3_open'] * (1 - row['percent']), 3)
#     df['CP'] = df['call_weigh'] / df['put_weigh']
#     # print(df)
#     return df


def monitor_one_optionP2(stock, endDay, buyDay, strikePrice, right, endHour, headerMessages, x=Queue()):
    startT = '{} {}:00:00'.format(endDay, int(endHour) + 8)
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
    high_rate = round(maxPrice / option_open_price - 1, 3)
    # print(high_rate)
    x.put([stock, high_rate, option_open_price, maxPrice, newPrice])
    # return option_open_price, maxPrice


def monitor_allOptionP2(stock_price_data, stock_list, gapPrice_list, endDay, buyDay, endHour, headerMessages):
    q = Queue()
    threads = []
    for priceData in stock_price_data:
        stock = priceData[0]
        openPrice = priceData[1]
        stock_index = stock_list.index(stock)
        gapPrice = gapPrice_list[stock_index]
        openStrike_p2 = float("%.1f" % (openPrice - openPrice % gapPrice)) + 2 * gapPrice
        threads.append(threading.Thread(target=monitor_one_optionP2, args=(stock, endDay, buyDay, openStrike_p2, 'call',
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
    print(result)
    df = pd.DataFrame(result)
    df.rename(columns={2: 'open', 3: 'high', 1: 'high_rate', 4: 'newPrice', 0: 'name'}, inplace=True)
    return df


if __name__ == '__main__':
    the_stock_open_list = [412.43, 331.31]  # 临时使用
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-05-24'
    the_endDay = '2023-05-24'
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6ImNSbThiM2tjd3hSVHNMbk5xRnFQNzFFZkE2UTdFQiIsImlzcyI6IkdMT0JBTCJ9.7DM_3TKEKFAbXbhk58Ulsv8xkrnjk7lkq5A65iOSnwj7GA0hY_0et9NEbXR6x0Pawskf29jOuxv6lGziI8TE2Q'
                          ]
    # spider_one_stockPrice('SPY', the_buyDay, the_endHour, q=Queue())
    # test = spider_all_stockPrice(the_stock_list, the_buyDay, the_endHour)
    # spider_one_optionTrades('SPY', the_endDay, the_buyDay, 410.0, 'call', the_endHour, 'p2', the_headerMessages)
    # spider_one_stockOption('SPY', the_endDay, the_buyDay, 412.43, 1, the_endHour, the_headerMessages)
    # test = spider_all_stockOption(the_stock_list, the_endDay, the_buyDay,
    #                               the_stock_open_list, the_gapPrice_list, the_endHour, the_headerMessages)
    # print(test)
    # test2 = calculate_CP(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_endHour, the_headerMessages)
    # print(test2)

