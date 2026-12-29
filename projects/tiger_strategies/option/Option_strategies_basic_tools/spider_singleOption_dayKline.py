import os
import time
import pandas as pd
import requests
import urllib3

urllib3.disable_warnings()

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 10)

# pd.set_option('max_colwidth', 500)

"""
注意：本程序爬取对象为某期权截止最近交易日的日K线数据，endDay时限约3月，超出的已被官方删除
"""


def get_singleOption_dayKline(endHour,stock, endDay, direction, strikePrice, headerMessages):
    if endHour == 4:
        timeArrays = time.strptime('{} 12:00:00'.format(endDay), "%Y-%m-%d %H:%M:%S")
    else:
        timeArrays = time.strptime('{} 13:00:00'.format(endDay), "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    print('正在获取期权单边日k线...')
    '''版本更新后有User-Agent，Authorization两项需更新！！！！！！！！'''
    headers = {
        'Host': 'option1.skytigris.cn',
        # 'Content-Type': 'application/json',
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'X-API-Version': 'v2',
        'User-Agent': UserAgent,
        'Accept-Language': 'zh-Hans-CN;q=2, en-GB;q=0.9',
        'Authorization': Authorization
        # 'Content-Length': '2'
    }
    '''osVer，keyfrom，appVer三项可删除！！！！！！！'''
    url = r'https://option1.skytigris.cn/option/kline/{}/?expiry={}000&strik' \
          r'e={}&right={}&account_id=446812&screenW=390&channel=modfut&deviceId=7b451fd1ca675ad' \
          r'3912057668d1a1e5b91e9ce8b&os=iOS&platform=iOS&appName=TigerTradeLite&' \
          r'vendor=AppStore&edition=full&lang=zh_CN&location=CHN&region=CHN&device=iPho' \
          r'ne%2013&device_model=iPhone&screenH=844'.format(stock, timeStamps, strikePrice, direction)
    data = requests.get(url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['items']
    df = pd.DataFrame(df)
    del df['openInt']
    del df['avgPrice']
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:-5])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        df.loc[index, 'time'] = otherStyleTime
    df['PreClose'] = df['close'].shift(1)
    # print(df)
    return df


if __name__ == '__main__':
    # t = pd.datetime.now()
    headerMessages = [
        'Stock/8.0.42 (iPhone; iOS 16.0; Scale/3.00) tigerbrokers',
        'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6ImpEbDdlcW9iVjhHanpWT2ZUUnplczdkY0pqOE9ZUCIsImlzcyI6IkdMT0JBTCJ9.GS9OlOJaGM42gabq3t_e53YXEnb0tG1N4yqvYqaQah7ihq9KcwRIjG4xU-HV-F1e7iFpzrfOKx-l8B3UZHOh8g'
    ]
    df = get_singleOption_dayKline('SPY', '2022-10-17', 'put', '366.0', headerMessages)
    print(df)
