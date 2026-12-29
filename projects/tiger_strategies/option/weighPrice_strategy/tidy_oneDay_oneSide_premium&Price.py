import pandas as pd
import requests
import time
import datetime
import os
import urllib3

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def getOptionPrice(stock, endDay, buyDay, strikePrice, right, endHour, headerMessages):
    startT = '{} {}:00:00'.format(endDay, int(endHour) + 8)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    # endT = str(startT + datetime.timedelta(hours=0))
    # print(startT, endT)
    timeArrays = time.strptime(str(startT), "%Y-%m-%d %H:%M:%S")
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
    stock_url = r'https://option1.skytigris.cn/option/kline/{}/?expiry={}000&stri' \
                r'ke={}&right={}&skin=1&location=CHN&lang=zh_CN&deviceId=7b451fd1ca675a' \
                r'd3912057668d1a1e5b91e9ce8b&screenH=844&region=CHN&channel=modfut&vendor=AppS' \
                r'tore&screenW=390&edition=full&appVer=8.0.8.2&os=iOS&keyfrom=TigerBrokers.8.' \
                r'0.8.2.iPhone&platform=iOS&appName=TigerTradeLite&osVer=16.1.1&device_model=' \
                r'iPhone&account_id=446812&license=TBNZ&device=iPhone%2013&m' \
                r'anualRefresh=1&period=day'.format(stock, timeStamps, strikePrice, right)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    # print(stock, endDay, buyDay, strikePrice, right)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    df['time'] = df['time'].astype('str')
    startT = '{} {}:00:00'.format(buyDay, int(endHour) + 8)
    goal_index = df[df['time'] == startT].index.tolist()[0]
    option_open_price = df.loc[goal_index, 'open']
    maxPrice = df.loc[goal_index, 'high']
    # print(option_open_price, maxPrice)
    # print(df)
    return option_open_price, maxPrice


def getStockOpenPrice(stock, buyDay, headerMessages):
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
                r'license=TBNZ&device=iPhone%2013&limit=480&manu' \
                r'alRefresh=1&right=br&symbol={}'.format(stock, stock)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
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
    # 提取目标时间当天的开盘价
    goal_index = df[df['time'] == buyDay].index.tolist()[0]
    stock_open_price = df.loc[goal_index, 'open']
    # print(stock_open_price)
    # print(df)
    return stock_open_price


def getOptionTrades(stock, endDay, open_minute, strikePrice, right, endHour, headerMessages):
    startT0 = '{} {}:00:00'.format(endDay, int(endHour) + 8)
    startT = datetime.datetime.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    endT = str(startT + datetime.timedelta(hours=0))
    timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    print('正在获取{}的{}方向trades数据...'.format(stock, right))
    '''版本更新后有User-Agent，Authorization两项需更新！！！！！！！！'''
    headers = {
        'Host': 'option1.skytigris.cn',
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
    url = r'https://option1.skytigris.cn/option/quote/{}/?skin=1&location=CHN&lang=zh_CN&deviceId=a' \
          r'YOUR_ID&screenH=667&region=CHN&channel=modfut&vendor=AppS' \
          r'tore&screenW=375&edition=full&appVer=8.1.2.0&os=iOS&keyfrom=TigerBrokers.8.1.2.0.iPhone&pl' \
          r'atform=iOS&appName=TigerTradeLite&osVer=16.3.1&device_model=iPad&account_id=446812&license' \
          r'=TBNZ&device=iPad%20Pro%2011-inch%203rd-gen%20(WiFi)&addInterestTarget=1&expiry={}000&nee' \
          r'dFutQuote=1&right={}&strike={}'.format(stock, timeStamps, right, strikePrice)
    data = requests.get(url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['trades']
    df = pd.DataFrame(df)
    # df只取前10%
    long = int(df.shape[0] * 1)
    df = df[:long]
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    # print(stock, endDay, buyDay, strikePrice, right)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    # 去除其他分钟数据
    open_time = '{} {}:{}:00'.format(endDay, int(endHour) + 17, open_minute + 30)
    for index, row in df.iterrows():
        if row['time'] == open_time:
            start_index = index
            # print(start_index)
            break
    print(df)
    df = df[start_index:]
    df = df.reset_index(inplace=False, drop=True)
    for index, row in df.iterrows():
        if row['time'] != open_time:
            end_index = index
            break
    df = df[:end_index]
    df = df.reset_index(inplace=False, drop=True)

    # 计算
    df['amount'] = df['volume'] * df['price']
    df['total_amount'] = df['amount'].cumsum()
    df['total_volume'] = df['volume'].cumsum()
    df['average_price'] = df['total_amount'] / df['total_volume']
    # print(df)
    open_price = df.loc[0, 'price']
    close_price = df.loc[df.shape[0] - 1, 'price']
    average_price = df.loc[df.shape[0] - 1, 'average_price']
    # print(df)
    # print(open_price, close_price , average_price)
    return open_price, close_price, average_price


def getStockTrades(stock, open_minute, buyDay, endHour, headerMessages):
    startT0 = '{} {}:{}:00'.format(buyDay, int(endHour) + 17, open_minute + 30)
    startT = datetime.datetime.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    timeArrays = time.strptime(str(startT), "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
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
    stock_url = r'https://hq2.skytigris.cn/stock_info/trade_tick/minute/{}?skin=1&location=CHN&lang=zh_CN&d' \
                r'eviceId=YOUR_ID&screenH=667&region=CHN&channel=modfut&vend' \
                r'or=AppStore&screenW=375&edition=full&appVer=8.1.2.0&os=iOS&keyfrom=TigerBrokers.8.1.2.0.iP' \
                r'hone&platform=iOS&appName=TigerTradeLite&osVer=16.3.1&device_model=iPad&account_id=446812' \
                r'&license=TBNZ&device=iPad%20Pro%2011-inch%203rd-gen%20(WiFi)&includeHourTrading=1&limit=100000000&' \
                r'minute={}000'.format(stock, timeStamps)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        # newTime = newTime[:10]  # 去除小时后单位
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    # 去除其他分钟数据
    for index, row in df.iterrows():
        if row['time'] == startT0:
            goal_index = index
            break
    df = df.loc[goal_index:]
    df = df.reset_index(inplace=False, drop=True)
    # 计算
    df['amount'] = df['volume'] * df['price']
    df['total_amount'] = df['amount'].cumsum()
    df['total_volume'] = df['volume'].cumsum()
    df['average_price'] = df['total_amount'] / df['total_volume']
    # print(df)
    open_price = df.loc[0, 'price']
    close_price = df.loc[df.shape[0] - 1, 'price']
    average_price = df.loc[df.shape[0] - 1, 'average_price']
    return open_price, close_price, average_price


def calculate(stock, endDay, buyDay, open_minute, headerMessages, gapPrice, endHour):
    stock_open, stock_close, stock_average = getStockTrades(stock, open_minute, buyDay, endHour, headerMessages)
    today_stock_open = getStockOpenPrice(stock, buyDay, headerMessages)
    # 经验性直接加减算法（稳定性高）
    openStrike_p2 = float("%.1f" % (today_stock_open - today_stock_open % gapPrice)) + 2 * gapPrice
    openStrike_p3 = float("%.1f" % (today_stock_open - today_stock_open % gapPrice)) + 3 * gapPrice
    openStrike_n2 = float("%.1f" % (today_stock_open - today_stock_open % gapPrice)) - 1 * gapPrice
    openStrike_n3 = float("%.1f" % (today_stock_open - today_stock_open % gapPrice)) - 2 * gapPrice
    # 获取期权价
    p2_open, p2_close, p2_average = getOptionTrades(stock, endDay, open_minute, openStrike_p2, 'call', endHour,
                                                    headerMessages)
    p3_open, p3_close, p3_average = getOptionTrades(stock, endDay, open_minute, openStrike_p3, 'call', endHour,
                                                    headerMessages)
    n2_open, n2_close, n2_average = getOptionTrades(stock, endDay, open_minute, openStrike_n2, 'put', endHour,
                                                    headerMessages)
    n3_open, n3_close, n3_average = getOptionTrades(stock, endDay, open_minute, openStrike_n3, 'put', endHour,
                                                    headerMessages)
    # print(p2_open, p2_close, p2_average)

    # 计算加权价
    open_weight = (stock_open + 2 * gapPrice - openStrike_p2) / gapPrice
    close_weight = (stock_close + 2 * gapPrice - openStrike_p2) / gapPrice
    average_weight = (stock_average + 2 * gapPrice - openStrike_p2) / gapPrice
    # 开盘法
    call_open_weighPrice = round(p3_open * open_weight + p2_open * (1 - open_weight), 3)
    put_open_weighPrice = round(n2_open * open_weight + n3_open * (1 - open_weight), 3)
    openCP = call_open_weighPrice / put_open_weighPrice
    # 收盘法
    call_close_weighPrice = round(p3_close * close_weight + p2_close * (1 - close_weight), 3)
    put_close_weighPrice = round(n2_close * close_weight + n3_close * (1 - close_weight), 3)
    closeCP = call_close_weighPrice / put_close_weighPrice
    # 平均法
    call_average_weighPrice = round(p3_average * average_weight + p2_average * (1 - average_weight), 3)
    put_average_weighPrice = round(n2_average * average_weight + n3_average * (1 - average_weight), 3)
    averageCP = call_average_weighPrice / put_average_weighPrice
    # 测算涨跌幅
    today_p2_open, today_p2_max = getOptionPrice(stock, endDay, buyDay, openStrike_p2, 'call', endHour, headerMessages)
    call_ratio = round((today_p2_max - today_p2_open) / today_p2_open, 3)
    today_n2_open, today_n2_max = getOptionPrice(stock, endDay, buyDay, openStrike_n2, 'put', endHour, headerMessages)
    put_ratio = round((today_n2_max - today_n2_open) / today_n2_open, 3)
    data = {'name': [stock], 'minute': [open_minute],
            'callRatio': [call_ratio], 'putRatio': [put_ratio],
            'stockAve1M': [stock_average], 'aveWeiCall': [call_average_weighPrice],
            'aveWeiPut': [put_average_weighPrice], 'aveCP': [averageCP],
            'stockOpen1M': [stock_open], 'openWeiCall': [call_open_weighPrice],
            'openWeiPut': [put_open_weighPrice], 'openCP': [openCP],
            'stockClose1M': [stock_close], 'closeWeiCall': [call_close_weighPrice],
            'closeWeiPut': [put_close_weighPrice], 'closeCP': [closeCP],

            }
    df = pd.DataFrame(data)
    startT0 = '{} {}:{}:00'.format(buyDay, int(endHour) + 17, open_minute + 30)
    print('{}在{}的开盘价{}，p2位{}，n2位{}'.format(stock, startT0,stock_open,openStrike_p2,openStrike_n2))
    print(df)
    return df


def cir(endDay, buyDay, headerMessages, endHour):
    year = int(str(buyDay).split()[0].split('-')[0])
    month = int(str(buyDay).split()[0].split('-')[1])
    day = int(str(buyDay).split()[0].split('-')[2])
    buyDay_weekdays = datetime.date(year, month, day).weekday() + 1
    if buyDay_weekdays == 5:
        stock_list = ['SPY', 'QQQ', 'AMZN', 'GOOGL', 'NVDA', 'MSFT', 'TSLA', 'META']
        gapPrice_list = [1, 1, 1, 1, 2.5, 2.5, 2.5, 2.5]
    else:
        stock_list = ['SPY', 'QQQ']
        gapPrice_list = [1, 1]
    df = pd.DataFrame()
    for num in range(len(stock_list)):
        dfx = calculate(stock_list[num], endDay, buyDay, 0, headerMessages, gapPrice_list[num], endHour)
        df = df.append(dfx)
    print('\n', df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Fut' \
          r'u\option_strategies\weightPrice_stratege\price_rate\price_rate\{}\{}'.format(year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


'''变量区'''
the_endDay = '2023-03-27'
the_buyDay = '2023-03-27'

if __name__ == '__main__':
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IjJPaEhCczVjYTZrVDlWQ3pkQldyZjltVjZqMkM4YSIsImlzcyI6IkdMT0JBTCJ9.u-7Uc-UkGNKyt4idB1pxK3xZjR_xv45eXnOgsu7DbiM7uezG19X1OSGS5x-6MuB2OSwtAoifYMgfTyDGeMRIRw'
                          ]
    the_endHour = 4
    # getOptionPrice('SPY', the_endDay, the_buyDay, '406.0', 'call', '5', the_headerMessages)
    # getStockOpenPrice('QQQ', '2022-12-09', the_headerMessages)
    """endDay, buyDay, headerMessages, endHour"""
    # cir(the_endDay, the_buyDay, the_headerMessages, the_endHour)
    # getStockTrades('SPY', 0, the_buyDay, the_endHour, the_headerMessages)
    # getOptionTrades('SPY', the_endDay, 0, 395.0, 'call', the_endHour, the_headerMessages)
    calculate('QQQ', the_endDay, the_buyDay, 5, the_headerMessages, 1, the_endHour)
