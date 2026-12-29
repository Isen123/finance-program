import pandas as pd
import requests
import time
import datetime
import urllib3
from copy import deepcopy
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def getStockTrades_part(stock, start_index, end_index, headerMessages):
    # startT = datetime.datetime.strptime(goalT, "%Y-%m-%d %H:%M:%S")
    # timeArrays = time.strptime(str(startT), "%Y-%m-%d %H:%M:%S")
    # timeStamps = int(time.mktime(timeArrays))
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
    stock_url = r'https://hq.skytigris.cn/stock_info/trade_tick/{}?symbol={}&beginIndex={}&' \
                r'endIndex={}&limit=10000&needStat=1&includeHourTrading=true&device=Windows&' \
                r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
                r'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
                r'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
                r'appName=TigerTrade&uuid=3505197790115727'.format(stock, stock, start_index, end_index)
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
    # print(df)
    return df


def getStockTrades(stock, buyDay, endHour, headerMessages):
    pace = 1000
    start_index = 0
    end_index = 1000
    startT = '{} {}:30:00'.format(buyDay, endHour + 17)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = startT + datetime.timedelta(hours=6.5)
    print(startT, endT)
    # 第0段处理(确定正确的pace和初始index）
    while True:
        try:
            df = getStockTrades_part(stock, start_index, end_index, headerMessages)
            print(df)
            t0 = df.iloc[0]['time'][:16]
            print(t0)
            if str(startT)[:16] == t0:
                break
            else:
                start_index = deepcopy(pace + start_index)
                end_index = deepcopy(pace + start_index)
        except:
            pace = int(pace / 10)
            end_index = deepcopy(pace + start_index)
    start_index = deepcopy(pace + start_index)
    end_index = deepcopy(pace + start_index)
    print(start_index, end_index, pace)
    # 中间段处理
    while True:
        # print(start_index, end_index)
        try:
            dfx = getStockTrades_part(stock, start_index, end_index, headerMessages)
            start_index = deepcopy(pace + start_index)
            end_index = deepcopy(pace + start_index)
            print('片段：')
            print(dfx)
            lastT = datetime.datetime.strptime(dfx.iloc[-1]['time'], "%Y-%m-%d %H:%M:%S")
            print(dfx.shape[0], pace)
            if pace == 1:
                if lastT >= endT:
                    break
                else:
                    df = df.append(dfx)
            elif lastT < endT:
                df = df.append(dfx)
            else:
                start_index -= pace
                end_index -= pace
                print(1 / 0)
            # print('拼接后')
            # print(df)
        except:
            pace = int(pace / 10)
            end_index = deepcopy(pace + start_index)
    df = df.reset_index(inplace=False, drop=True)
    print('最终结果：')
    print(df)
    # # 计算保存时间
    # t = buyDay
    # year = int(str(t).split()[0].split('-')[0])
    # month = int(str(t).split()[0].split('-')[1])
    # day = int(str(t).split()[0].split('-')[2])
    # # 创建文件夹
    # way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_ga' \
    #       r'ther\stock_tick_data(tigerOld1)\{}\{}\{}'.format(stock, year, month)
    # try:
    #     os.makedirs(way)
    # except:
    #     pass
    # df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_endDay = '2023-06-26'
    the_buyDay = '2023-06-26'
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    the_endHour = 4
    df = getStockTrades_part('SPY', 0, 10000, the_headerMessages)
    print(df)
    # getStockTrades('IZM', the_buyDay, the_endHour, the_headerMessages)
