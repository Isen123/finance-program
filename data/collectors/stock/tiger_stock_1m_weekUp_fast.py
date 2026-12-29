import json
import pandas as pd
import requests
import time
import urllib3
import datetime
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def spider_1minute_1part(stock, endT, headerMessages):
    Authorization = headerMessages[0]
    headers = {
        'Host': 'hq2.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        # 'Connection': 'keep-alive',
        # 'User-Agent': 'TigerTradeLite-Desktop/Win',
        'Authorization': Authorization,
        # 'PermVersion': '1704792248724',
        # 'Content - Length': '277'
    }
    request_body = {
        "items": [
            {
                "beginTime": "-1",
                "endTime": endT,
                "limit": "50000",
                "period": "1min",
                "reqId": "US",
                "right": "br",  # 前复权
                "symbol": stock,
                "withAvg": False  # 不加均价
            }
        ]
    }

    stock_url = (r'https://hq2.skytigris.cn/stock_info/candle_stick/global'
                 r'?device=Windows&osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.27.2.0'
                 r'&version=8.27.2.0&deviceId=YOUR_DEVICE_ID&screenH=1600'
                 r'&screenW=2560&lang=zh_CN&vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full'
                 r'&region=CHN&license=TBNZ&appName=TigerTradeLite&uuid=3505197790115727')
    # print(stock_url)
    data = requests.post(stock_url, data=json.dumps(request_body), headers=headers, verify=False).json()
    df = data['new_coin_1h']['items'][0]['items']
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
    # print(df)
    return df


def spider_1minute_1stock(stock, start, end, headerMessages):
    year = int(start[:4])
    month = int(start[5:7])
    # print(year, month)
    df = pd.DataFrame()
    endT = -1
    while True:
        try:
            dfx = spider_1minute_1part(stock, endT, headerMessages)
        except:
            break
        # print(dfx)
        endT = str(dfx.iloc[0]['time'])
        endT = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
        endT = int(time.mktime(endT))
        endT = '{}000'.format(str(endT))
        df = pd.concat([dfx, df], axis=0)
    df['time'] = pd.to_datetime(df['time'])
    # 美东时间
    df['time'] = df['time'] - pd.Timedelta(hours=12)
    # 计算时间限定范围
    start_date = datetime.datetime.strptime('{} 01:00:00'.format(start), '%Y-%m-%d %H:%M:%S')
    end_date = datetime.datetime.strptime('{} 23:00:00'.format(end), '%Y-%m-%d %H:%M:%S')
    # 取出限定范围df
    df = df[df['time'] > start_date]
    df = df[end_date > df['time']]
    df = df.reset_index(drop=True)
    print('---------------------{}爬取df：'.format(stock))
    print(df)
    try:
        df0 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\data\stock\1mi'
                          r'n\year_{}\month_{}_fast\p0\{}'.format(year, month, stock))
        print('---------------------{}原df：'.format(stock))
        print(df0)
        df0['time'] = pd.to_datetime(df0['time'])
        df0_endT = df0.iloc[-1]['time']
        # print(df0_endT)
        df1 = df[df['time'] > df0_endT]
        print('---------------------{}添加df：'.format(stock))
        print(df1)
        df = df0._append(df1, ignore_index=True)
        df = df.dropna(how='any', axis=1)
        # df = df.reset_index(drop=True)
        print('---------------------{}结果df：'.format(stock))
        print(df)
    except:
        pass
    # 储存
    way = (r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\da'
           r'ta\stock\1min\year_{}\month_{}_fast\p0'.format(year, month))
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, stock), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjgyNzI5NTgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoibGx1N1U1UHpDMXZrb2hnSDN2VlFQU0NSRm8yNVdyIn0.q6fctXv6PCE3PIu27QO0IYdWK330eqMWhs0neydRgbo8SlhZl6AYAlXHQAVqJPxvb2Q6bkNdMBbZKXFa8sysPA'
    ]
    # spider_1minute_1part('SPY',-1,the_headerMessages)
    for st in ['QQQ', 'SPY', 'IWM']:
        spider_1minute_1stock(st, '2024-10-01', '2024-10-31', the_headerMessages)
