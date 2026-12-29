import pandas as pd
import requests
import time
import datetime
import os
import urllib3
import numpy

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def getOptionTrades(stock, buyDay, endDay, strikePrice, right, endHour, headerMessages):
    startT0 = '{} {}:00:00'.format(endDay, int(endHour) + 8)
    timeArrays = time.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    # 计算截止时间
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    startT = datetime.datetime.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    startT = startT + datetime.timedelta(hours=9.5)
    endT = startT + datetime.timedelta(hours=6.5)
    print('正在获取{}的{}-{}的trades数据...'.format(stock, strikePrice, right))
    headers = {
        'Host': 'option1.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'Authorization': Authorization
    }
    url = r'https://option3.skytigris.cn/option/trade/{}?expiry={}000&' \
          r'strike={}&right={}&beginIndex=-1&endIndex=-1&limit=1000000&needStat=0&device=Windows&' \
          r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
          r'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
          r'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
          r'appName=TigerTrade&uuid=3505197790115727'.format(stock, timeStamps, strikePrice, right)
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
        # 去除秒级（可选）
        # otherStyleTime = str(otherStyleTime)[:-2]
        # otherStyleTime = '{}00'.format(otherStyleTime)
        # 将转化好的时间装进一个列表里
        newTimeList0.append(otherStyleTime)
    # 将时间列表融合进dataframe
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    # print(stock, endDay, buyDay, strikePrice, right)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    '''去除盘后交易时间'''
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    df = df[endT > df['time']]
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_gather\op' \
          r'tion_trades_data\{}\{}\{}\{}'.format(stock, year, month, day)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}-{}'.format(way, right, strikePrice), index=False, encoding='utf-8-sig')


def getStockRoughPrice(stock, buyDay, headerMessages):
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'hq.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'Authorization': Authorization
    }
    stock_url = 'https://hq.skytigris.cn/stock_info/candle_stick/day/{}?limit=3&right=br&' \
                'beginTime=-1&endTime=-1&withAvg=true&device=Windows&osVer=Win%2010.0&' \
                'os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
                'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&' \
                'lang=zh_CN&vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&' \
                'region=CHN&license=TBNZ&appName=TigerTrade&uuid=3505197790115727'.format(stock)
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
    # print(df)
    # 提取目标时间当天的开盘价
    goal_index = df[df['time'] == buyDay].index.tolist()[0]
    # stock_open_price = df.loc[goal_index, 'open']
    stock_high_price = df.loc[goal_index, 'high']
    stock_low_price = df.loc[goal_index, 'low']
    # print(df)
    # print(stock_high_price, stock_low_price)
    return stock_high_price, stock_low_price


def gather_oneStock_allOption(stock, gapPrice, buyDay, endDay, endHour, headerMessages):
    stock_high_price, stock_low_price = getStockRoughPrice(stock, buyDay, headerMessages)
    high_strike = float("%.1f" % (stock_high_price - stock_high_price % gapPrice)) + 5 * gapPrice
    low_strike = float("%.1f" % (stock_low_price - stock_low_price % gapPrice)) - 4 * gapPrice
    print('今日{}最低{}最高{}，爬取{}--{}'.format(stock, stock_low_price, stock_high_price, low_strike, high_strike))
    # threads = []
    oneSt_allOp_failList = []
    for strikePrice in numpy.arange(low_strike, high_strike + gapPrice, gapPrice):
        # print(strikePrice)
        try:
            getOptionTrades(stock, buyDay, endDay, strikePrice, 'call', endHour, headerMessages)
        except:
            print('期权爬取故障！！！')
            oneSt_allOp_failList.append([stock, strikePrice, 'call'])
        try:
            getOptionTrades(stock, buyDay, endDay, strikePrice, 'put', endHour, headerMessages)
        except:
            print('期权爬取故障！！！')
            oneSt_allOp_failList.append([stock, strikePrice, 'put'])
    return oneSt_allOp_failList


if __name__ == '__main__':
    '''变量区'''
    the_endDay = '2023-06-28'
    the_buyDay = '2023-06-28'
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    the_endHour = 4
    getOptionTrades('SPY', the_buyDay, the_endDay, 427.0, 'call', the_endHour, the_headerMessages)
    # getStockRoughPrice('SPY', the_buyDay, the_headerMessages)
    # oneSt_allOp_failList = gather_oneStock_allOption('QQQ', 1, the_buyDay, the_endDay, the_endHour, the_headerMessages)
    # print(oneSt_allOp_failList)
