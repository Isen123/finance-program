import pandas as pd
import requests
import time
import datetime
import os
import urllib3

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def getStockTrades_part(stock, goalT, buyDay, endHour, headerMessages):
    startT = datetime.datetime.strptime(goalT, "%Y-%m-%d %H:%M:%S")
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
    stock_url = r'https://hq2.skytigris.cn/stock_info/trade_tick/{}?skin=1&location=CHN&lang=zh_CN&d' \
                r'eviceId=YOUR_ID&screenH=667&region=CHN&channel=modfut&vend' \
                r'or=AppStore&screenW=375&edition=full&appVer=8.1.2.0&os=iOS&keyfrom=TigerBrokers.8.1.2.0.iP' \
                r'hone&platform=iOS&appName=TigerTradeLite&osVer=16.3.1&device_model=iPad&account_id=446812' \
                r'&license=TBNZ&device=iPad%20Pro%2011-inch%203rd-gen%20(WiFi)&includeHourTrading=1&limit=10000&' \
                r'minute={}000'.format(stock, timeStamps)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    print(df)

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
    goalTX = str(df.loc[0, 'time'])[:-2] + '00'
    print(df)
    return df, goalTX


def getStockTrades(stock, buyDay, endHour, headerMessages):
    startT = '{} {}:30:00'.format(buyDay, int(endHour) + 17)
    startTS = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = str(startTS + datetime.timedelta(hours=6.5))
    df, goalT = getStockTrades_part(stock, endT, buyDay, endHour, headerMessages)
    for index, row in df.iterrows():
        if row['time'][:16] == goalT[:16] or row['time'][:16] == endT[:16]:
            df = df.drop([index])
    print('原始：')
    print(df)
    while True:
        df2, goalT2 = getStockTrades_part(stock, goalT, buyDay, endHour, headerMessages)
        print('判断是否裁剪：')
        print(df2.loc[0, 'time'], startT)
        if df2.loc[0, 'time'] != startT:
            for index, row in df2.iterrows():
                if row['time'][:16] == goalT2[:16]:
                    df2 = df2.drop([index])
                else:
                    break
        print('拼接：')
        print(df2)
        goalT = goalT2
        df = df2.append(df)
        df = df.reset_index(inplace=False, drop=True)
        print(df.loc[0, 'time'], startT)
        print('合成后：')
        print(df)
        print('判断是否结束：')
        print(df.loc[0, 'time'], startT)
        if df.loc[0, 'time'] == startT:
            break
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_ga' \
          r'ther\stock_tick_data(tigerOld)\{}\{}\{}'.format(stock, year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


'''变量区'''
the_endDay = '2023-04-06'
the_buyDay = '2023-04-06'
if __name__ == '__main__':
    the_headerMessages = ['Stock/8.1.31 (iPad; iOS 16.3.1; Scale/2.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IjhDRWtVOXZZQUxKbW5tek5vNE53bmhubGdseTdTcCIsImlzcyI6IkdMT0JBTCJ9.FNwSNxGpgiRuc-7n9qQ3BqXJiwieAQloxHuK_CWb3CylEejaycOpZCLcvPMMrCfBIZ1NuddYe7sFpHweXJ8fWg'
                          ]
    the_endHour = 4
    stock_list = ['SPY', 'QQQ']
    for the_stock in stock_list:
        getStockTrades(the_stock, the_buyDay, the_endHour, the_headerMessages)
    # getStockTrades_part('SPY', '2023-04-06 09:35:00', the_buyDay, the_endHour, the_headerMessages)
