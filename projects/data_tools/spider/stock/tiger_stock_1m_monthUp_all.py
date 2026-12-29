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
    # print('---------------------{}爬取df：'.format(stock))
    # print(df)
    return df


def spider_1min_allStock(start, end, headerMessages):
    year = int(start[:4])
    month = int(start[5:7])
    df_list = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_data'
                          r'base\data\stock\1min\temporary_month_spider_list')
    print(df_list)
    file_list = []
    # start_time_wrong_list = []
    for i in range(0, df_list.shape[0]):
        print(i)
        pageX = list(df_list[df_list.index == i].iloc[0])
        pageX = [x_ for x_ in pageX if x_ == x_]
        column_num = 0
        for st in pageX:
            column_num += 1
            print('page{},{}---------{}'.format(i, column_num, st))
            print("失败：{}".format(file_list))
            # print("异常日期：{}".format(start_time_wrong_list))
            try:
                df_stock = spider_1minute_1stock(st, start, end, headerMessages)
                # start_time = df_stock.iloc[0]['time']
                # if start_time != datetime.datetime.strptime('{} 21:30:00'.format(start)
                #         , '%Y-%m-%d %H:%M:%S'):
                #     start_time_wrong_list.append(st)
                print(df_stock)
                # 保存
                way = (r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\data\sto'
                       r'ck\1min\year_{}_all\month_{}_all\p{}'.format(year, month, i))
                try:
                    os.makedirs(way)
                except:
                    pass
                df_stock.to_csv(r'{}\{}'.format(way, st), index=False, encoding='utf-8-sig')
            except:
                file_list.append(st)
        i += 1


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MzEwMzY0NzQsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiR1lXaEVPVzdDOEh5OUROYnhQNkl6TUlaRjVUUERoIn0.3euhl4RDzxlIpZdvfPlHv9WfY8lxoTsriIR8qPtuOEZQ1YLILXYWfCX2nOzoIEt8COxQu9Uq0K-JtY9qsXv8dw'
    ]
    # spider_1minute_1part('SPY',-1,the_headerMessages)
    # spider_1minute_1stock('QQQ', '2024-10-01', '2024-10-31', the_headerMessages)
    spider_1min_allStock('2024-10-01', '2024-10-31  ', the_headerMessages)
