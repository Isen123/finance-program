import pandas as pd
import requests
import time
import datetime
import os
import urllib3
from tiger_stock_1d import get_stock_day_tiger

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 3)


def spider_1day_1strike(stock, endDay, strikePrice, right, headerMessages):
    expiry = time.strptime('{} 14:00:00'.format(endDay), "%Y-%m-%d %H:%M:%S")
    expiry = int(time.mktime(expiry))
    Authorization = headerMessages[0]
    headers = {
        'Host': 'option3.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        # 'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'PermVersion': '1722614571880',
        'Authorization': Authorization}
    url = (r'https://option3.skytigris.cn/option/trade/{}?expiry={}000&strike={}&'
           r'right={}&beginIndex=-1&endIndex=-1&limit=300000&needStat=0&device=Windows&osVer=Win%2010.0&'
           r'os=Windows&platform=desktop-win&appVer=8.28.2.0&version=8.28.2.0&deviceId=YOUR_DEVICE_ID'
           r'8-9429-B0367F2D8722&screenH=1600&screenW=2560&lang=zh_CN&vendor=itiger&channel=PC&'
           r'keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&appName=TigerTradeLite&'
           r'uuid=3505197790115727'.format(stock, expiry, strikePrice, right))
    data = requests.get(url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['trades']
    df = pd.DataFrame(df)
    # 整理df,将时间戳转化为时间格式
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        newTimeList0.append(otherStyleTime)
    # 将时间列表融合进dataframe
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    # print(stock, endDay, buyDay, strikePrice, right)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    #去除盘后
    startT = df.iloc[0]['time'][:13]
    startT = '{}:30:00'.format(startT)
    startT = datetime.datetime.strptime(startT, '%Y-%m-%d %H:%M:%S')
    endT = startT + pd.Timedelta(hours=6.5)
    # print(startT, endT)
    df['time'] = pd.to_datetime(df['time'])
    df = df[df['time'] < endT]
    print(stock, endDay, strikePrice, right)
    print(df)
    return df


def spider_1day_allStrike(stock, buyDay, endDay, gapPrice, headerMessages):
    year = int(buyDay[:4])
    month = int(buyDay[5:7])
    day = int(buyDay[8:10])
    # print(year,month,day)
    df_stock = get_stock_day_tiger(stock, headerMessages)
    try:
        stock_open = int(df_stock[df_stock['time'] == '{} 12:00:00'.format(buyDay)]['open'].iloc[0])
    except:
        stock_open = int(df_stock[df_stock['time'] == '{} 13:00:00'.format(buyDay)]['open'].iloc[0])
    #爬取分析单个股票单个结束日的30区间期权
    print('正在爬取分析{} {}'.format(stock, endDay))
    fail_list = []
    print('开盘int：{}，分析范围：{}-{}'.format(stock_open, stock_open - gapPrice * 25,
                                             stock_open + gapPrice * 25 + 1))
    for strike in range(stock_open - gapPrice * 25, stock_open + gapPrice * 25 + 1):
        strike = float(strike)
        for direct in ['call', 'put']:
            try:
                df = spider_1day_1strike(stock, endDay, strike, direct, headerMessages)
                way = (r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\data\option\tic'
                       r'k\{}\{}\month_{}\day_{}\{}_end'.format(stock, year, month, day, endDay))
                # print(way)
                try:
                    os.makedirs(way)
                except:
                    pass
                df.to_csv(r'{}\{}-{}'.format(way, direct, strike), index=False, encoding='utf-8-sig')
            except:
                fail_list.append('{} {} {} {}'.format(stock, endDay, strike, direct))
    print('{} {}失败名单：{}'.format(stock, endDay, fail_list))


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjgyNzI5NTgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoibGx1N1U1UHpDMXZrb2hnSDN2VlFQU0NSRm8yNVdyIn0.q6fctXv6PCE3PIu27QO0IYdWK330eqMWhs0neydRgbo8SlhZl6AYAlXHQAVqJPxvb2Q6bkNdMBbZKXFa8sysPA'
    ]
    # spider_1day_1strike('QQQ', '2024-08-07', 425.0, 'call', the_headerMessages)
    # spider_1day_allStrike('QQQ', '202 4-08-02', '2024-08-05', 1, the_headerMessages)

    the_buyDay = '2024-10-04'
    for endDay in [the_buyDay, '2024-10-07', '2024-10-08', '2024-10-09', '2024-10-10']:
        for st in ['QQQ', 'SPY']:
            spider_1day_allStrike(st, the_buyDay, endDay, 1, the_headerMessages)
