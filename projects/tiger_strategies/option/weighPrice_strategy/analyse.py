import os
import pandas as pd
# from spider_singleOption_list import get_option_list
from tidy_oneDay_buyWay import the_headerMessages, the_endHour
import requests
import time
import datetime

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)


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
    maxPrice = df.loc[goal_index, 'high']
    # print(option_open_price, maxPrice)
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


def calculate_premium(stock, endDay, buyDay, headerMessages, endHour):
    """获取开盘股价"""
    stock_open_price = getStockOpenPrice(stock, buyDay, headerMessages)
    """计算行权价位"""
    # 1.期权列表自动化算法（列表有不稳定风险）
    # option_list = get_option_list(stock, endDay, headerMessages, endHour)
    # for index, row in option_list.iterrows():
    #     if row['strike'] > stock_open_price:
    #         open_index = index
    #         break
    # # print(option_list)
    # # print(open_index)
    # openStrike_p2 = option_list.loc[open_index + 1, 'strike']
    # openStrike_p3 = option_list.loc[open_index + 2, 'strike']
    # openStrike_n2 = option_list.loc[open_index - 2, 'strike']
    # openStrike_n3 = option_list.loc[open_index - 3, 'strike']
    # 2.经验性直接加减算法（稳定性高）
    openStrike_p2 = '{}.0'.format(int(stock_open_price) + 2)
    openStrike_p3 = '{}.0'.format(int(stock_open_price) + 3)
    openStrike_n2 = '{}.0'.format(int(stock_open_price) - 1)
    openStrike_n3 = '{}.0'.format(int(stock_open_price) - 2)
    # 获取期权开盘价
    openOptionPrice_p2, p2max = getOptionPrice(stock, endDay, buyDay, openStrike_p2, 'call', endHour, headerMessages)
    openOptionPrice_p3 = getOptionPrice(stock, endDay, buyDay, openStrike_p3, 'call', endHour, headerMessages)[0]
    openOptionPrice_n2, n2max = getOptionPrice(stock, endDay, buyDay, openStrike_n2, 'put', endHour, headerMessages)
    openOptionPrice_n3 = getOptionPrice(stock, endDay, buyDay, openStrike_n3, 'put', endHour, headerMessages)[0]
    # 测算加权价
    weight = stock_open_price - int(stock_open_price)
    call_weighPrice = round(openOptionPrice_p3 * weight + openOptionPrice_p2 * (1 - weight), 3)
    put_weighPrice = round(openOptionPrice_n2 * weight + openOptionPrice_n3 * (1 - weight), 3)
    print('{}的c2：{}， p2：{}'.format(stock, openStrike_p2, openStrike_n2))
    print('c2开盘：{}， c3开盘：{}， p2开盘：{}， p3开盘：{}'.format(openOptionPrice_p2, openOptionPrice_p3,
                                                      openOptionPrice_n2, openOptionPrice_n3))
    # 测算涨跌幅
    call_ratio = round((p2max - openOptionPrice_p2) / openOptionPrice_p2, 3)
    put_ratio = round((n2max - openOptionPrice_n2) / openOptionPrice_n2, 3)
    data = {'name': [stock], 'open': [stock_open_price], 'c2openWeighPrice': [call_weighPrice],
            'p2openWeighPrice': [put_weighPrice], 'c2ratio': [call_ratio], 'p2ratio': [put_ratio]}
    df = pd.DataFrame(data)
    print(df, '\n')


def cir(endDay, buyDay, headerMessages, endHour):
    year = int(str(buyDay).split()[0].split('-')[0])
    month = int(str(buyDay).split()[0].split('-')[1])
    day = int(str(buyDay).split()[0].split('-')[2])
    buyDay_weekdays = datetime.date(year, month, day).weekday() + 1
    if buyDay_weekdays == 5:
        allBuyWay_stock_list = ['QQQ', 'SPY']
    else:
        allBuyWay_stock_list = ['QQQ', 'SPY']
    for stock in allBuyWay_stock_list:
        calculate_premium(stock, endDay, buyDay, headerMessages, endHour)


the_endDay = '2022-12-29'
the_buyDay = '2022-12-29'
if __name__ == '__main__':
    # getOptionPrice('SPY', the_endDay, the_buyDay, '406.0', 'call', '5', the_headerMessages)
    # getStockOpenPrice('QQQ', '2022-12-20', the_headerMessages)
    # calculate_premium('SPY', '2022-12-01', '2022-12-01', the_headerMessages, the_endHour)
    """endDay, buyDay, headerMessages, endHour"""
    cir(the_endDay, the_buyDay, the_headerMessages, the_endHour)
