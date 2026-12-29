import pandas as pd
import requests
import time
import urllib3
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def getStockTrades_tiger1m(stock, buyDay, headerMessages):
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
    stock_url = r'https://hq.skytigris.cn/stock_info/trade_tick/{}?symbol={}&beginIndex={}&' \
                r'endIndex={}&limit=10000&needStat=1&includeHourTrading=true&device=Windows&' \
                r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
                r'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
                r'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
                r'appName=TigerTrade&uuid=3505197790115727'.format(stock, stock, 0, 10000)
    print(stock_url)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['items']
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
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
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_ga' \
          r'ther\stock_tick_data(tiger1m)\{}\{}\{}'.format(stock, year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_endDay = '2024-01-08'
    the_buyDay = '2024-01-08'
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MDU2NTYyNDgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiQXJlUjliRVhsMmZ4emF0bnBNTXlISlZpTDRLQ245In0.8O2yK4w36pDGhOcZXcJmgiljuCK6Y9X7jdziUix6oPNAvtA0Tc48ZkgMMZt25q8ZOtBqALNcP5vwrEyUZzrT4A'
                          ]
    the_endHour = 4
    getStockTrades_tiger1m('TSLA', the_buyDay, the_headerMessages)
