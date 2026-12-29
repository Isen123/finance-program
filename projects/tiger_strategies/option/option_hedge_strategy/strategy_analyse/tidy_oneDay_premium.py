import pandas as pd
from spider_singleOption_list import get_option_list
from tidy_oneDay_buyWay import the_headerMessages, the_endHour, the_endDay, the_buyDay
import requests
import time
import datetime
import os
from spider_singleOption_dayTrades import get_singleOption_dayTrades

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def getOptionPrice(stock, endDay, buyDay, strikePrice, right, endHour, headerMessages):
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
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    df['time'] = df['time'].astype('str')
    df['time'] = df['time'].astype('str')
    startT = '{} {}:00:00'.format(buyDay, int(endHour) + 8)
    goal_index = df[df['time'] == startT].index.tolist()[0]
    option_open_price = df.loc[goal_index, 'open']
    return option_open_price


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


def calculate_premium(stock, endDay, buyDay, headerMessages, gapPrice, endHour):
    """获取开盘股价"""
    stock_open_price = getStockOpenPrice(stock, buyDay, headerMessages)
    # print(stock_open_price, stock_open_priceW)
    """获取期权列表"""
    option_list = get_option_list(stock, endDay, headerMessages, endHour)
    # print(option_list)
    for index, row in option_list.iterrows():
        if row['strike'] > stock_open_price:
            Close_index = index
            break
    # print(gapPrice)
    openStrike_p2 = option_list.loc[Close_index + 1*gapPrice, 'strike']
    openStrike_p3 = option_list.loc[Close_index + 2*gapPrice, 'strike']
    openOptionPrice_p2 = getOptionPrice(stock, endDay, buyDay, openStrike_p2, 'call', endHour, headerMessages)
    # print(openOptionPrice_p2, openOptionPrice_p2W)
    openOptionPrice_p3 = getOptionPrice(stock, endDay, buyDay, openStrike_p3, 'call', endHour, headerMessages)
    premiumRate2 = round((openStrike_p2 + openOptionPrice_p2 - stock_open_price) / stock_open_price, 5)
    premiumRate3 = round((openStrike_p3 + openOptionPrice_p3 - stock_open_price) / stock_open_price, 5)

    print('{}开盘价{}'.format(stock, stock_open_price))
    print('p2期权开盘价{} 行权位{} 溢价率{}'.format(openOptionPrice_p2, openStrike_p2, premiumRate2))
    print('p3期权开盘价{} 行权位{} 溢价率{}'.format(openOptionPrice_p3, openStrike_p3, premiumRate3))
    # gapPrice = (openStrike_p3 - openStrike_p2)
    premiumRate = ((stock_open_price + gapPrice * 2 - openStrike_p2) * premiumRate3 +
                   (openStrike_p3 - stock_open_price - gapPrice * 2) * premiumRate2) / gapPrice
    premiumRate = round(premiumRate, 5)
    print('最终综合溢价率{}%'.format(premiumRate * 100))
    data = {'name': [stock],
            'stockOpen': [stock_open_price], 'premiumRate': [premiumRate],
            'openStrike_p2': [openStrike_p2], 'openOption_p2': [openOptionPrice_p2], 'premiumRate2': [premiumRate2],
            'openStrike_p3': [openStrike_p3], 'openOption_p3': [openOptionPrice_p3], 'premiumRate3': [premiumRate3],
            }
    df = pd.DataFrame(data)
    print(df, '\n')
    return df


def cir(endDay, buyDay, headerMessages, endHour):
    year = int(str(buyDay).split()[0].split('-')[0])
    month = int(str(buyDay).split()[0].split('-')[1])
    day = int(str(buyDay).split()[0].split('-')[2])
    buyDay_weekdays = datetime.date(year, month, day).weekday() + 1
    if buyDay_weekdays == 5:
        stock_list = ['SPY', 'QQQ', 'AAPL', 'TSLA', 'AMZN', 'META']
        gapPrice_list = [1, 1, 1, 1, 1, 1]
        # change_rate_list = ['AAPL', 'TSLA', 'AMZN', 'META']
    else:
        stock_list = ['SPY', 'QQQ']
        gapPrice_list = [1, 1]
    df = pd.DataFrame()
    for num in range(len(stock_list)):
        dfx = calculate_premium(stock_list[num], endDay, buyDay, headerMessages, gapPrice_list[num], endHour)
        df = df.append(dfx)
        # print(df)
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\op' \
          r'tion_hedge_strategy\strategy_analyse\premium_rate\{}\{}'.format(year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')
    return df


if __name__ == '__main__':
    # getOptionPrice('SPY', '2022-12-15', '150.0', '5', the_headerMessages)
    # getStockOpenPrice('SPY', '2022-12-15', the_headerMessages)
    # calculate_premium('SPY', '2022-11-16', '2022-11-15', the_headerMessages,1, the_endHour)
    """        endDay, buyDay, headerMessages, endHour, day_num"""
    df = cir(the_endDay, the_buyDay, the_headerMessages, the_endHour)
