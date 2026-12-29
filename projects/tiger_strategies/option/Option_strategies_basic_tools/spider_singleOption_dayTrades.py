import os
import time
import pandas as pd
import requests
import urllib3
import datetime

urllib3.disable_warnings()  # 防止警告

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)

# pd.set_option('max_colwidth', 500)
"""
注意：本程序爬取对象为某期权的最近交易日的日内trades数据，endDay时限约1天，超出的已被官方删除
"""


def get_singleOption_dayTrades(stock, endDay, direction, strikePrice,
                               endHour, headerMessages, afterHourTrading=False, df_part=1):
    startT = '{} 13:00:00'.format(endDay)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = str(startT + datetime.timedelta(hours=0))
    timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    print('正在获取期权{}方向trades数据...'.format(direction))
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
    '''osVer，keyfrom，appVer三项可删除！！！！！！！'''
    # try:
    url = r'https://option3.skytigris.cn/option/quote/{}/?skin=1&location=CHN&lang=zh' \
          r'_CN&deviceId=YOUR_DEVICE_ID&screenH=844&region=CH' \
          r'N&channel=modfut&vendor=AppStore&screenW=390&edition=full&appVer=8.0.6.0&os=' \
          r'iOS&keyfrom=TigerBrokers.8.0.6.0.iPhone&platform=iOS&appName=TigerTradeLite&osVer=16.1&d' \
          r'evice_model=iPhone&account_id=446812&license=TBNZ&device=iPhone%2013&addInterestTarget=1&e' \
          r'xpiry={}000&needFutQuote=1&right={}&strike={}'.format(stock, timeStamps, direction, strikePrice)
    data = requests.get(url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['trades']
    # except:
    #     url = r'https://option2.skytigris.cn/option/quote/{}/?&account_id=446812&scree' \
    #           r'nW=390&channel=modfut&deviceId=7b4' \
    #           r'YOUR_ID&os=iOS&platform=iOS&appName=TigerTradeLit' \
    #           r'e&vendor=AppStore&edition=full&lang=zh_CN&location=CHN&' \
    #           r'region=CHN&device=iPhone%2013&device_model=iPhone&s' \
    #           r'creenH=844&expiry={}000&right={}&strike={}'.format(stock, timeStamps, direction, strikePrice)
    #     new_coin_1h = requests.get(url, headers=headers, verify=False).json()
    #     # print(new_coin_1h)
    #     df = new_coin_1h['trades']
    df = pd.DataFrame(df)
    # print(df)
    # df只取前10%
    long = int(df.shape[0] * df_part)
    df = df[:long]
    '''整理df,将时间戳转化为时间格式'''
    # print('正在整理期权{}方向trades数据....'.format(direction))
    # df = new_coin_1h['minutes']
    # df=pd.DataFrame(df)
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        # print(timeStamp)
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        # df.loc[index, 'time'] = newTime # 这里用loc方法太慢！！！！！！！
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    # print(df)

    '''数据整合到新df'''
    newTimeList = list(set(newTimeList0))
    newTimeList.sort(key=newTimeList0.index)
    dfNew = pd.DataFrame()
    i = 0
    for newT in newTimeList:
        dft = df[df['time'] == newT]
        dft = dft.copy()  # 防止警告
        dft['cumVolume'] = dft['volume'].cumsum()
        open = dft.iloc[0]['price']
        close = dft.iloc[-1]['price']
        high = dft['price'].max()
        low = dft['price'].min()
        volume = dft.iloc[-1]['cumVolume']
        dfNew.loc[i, 'time'] = newT
        dfNew.loc[i, 'open'] = open
        dfNew.loc[i, 'close'] = close
        dfNew.loc[i, 'high'] = high
        dfNew.loc[i, 'low'] = low
        dfNew.loc[i, 'volume'] = volume
        i += 1
    '''去除盘后交易时间'''
    if not afterHourTrading:
        for index, row in dfNew.iterrows():
            # print(int(str(row['time'])[11:13]) , endHour)
            if int(str(row['time'])[11:13]) == endHour:
                dfNew = dfNew.drop([index])
    else:
        pass

    # print(dfNew)
    print('期权单日{}方向trades数据任务完成！！！'.format(direction))
    return dfNew


if __name__ == '__main__':
    # t = pd.datetime.now()
    the_headerMessages = [
        'Stock/8.0.70 (iPhone; iOS 16.1; Scale/3.00) tigerbrokers',
        'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlRjR0pVVWhIcm4wZVBvOFJ2WEo5Y1dSTzYwVmw5SiIsImlzcyI6IkdMT0JBTCJ9.Us-YuN57goi5EpQxpsMauwqa4YGABLA3JlMReatBjS-zx-lJH1S2pDDmQ6CySi0JFjp5TWY_NOQXaxYp052isw'
    ]
    df = get_singleOption_dayTrades('SPY', '2023-01-03', 'call', '385.0', 5, the_headerMessages,
                                    # afterHourTrading=True
                                    )
    print(df)
