import os
import pandas as pd
import requests
import urllib3
import time
import datetime

urllib3.disable_warnings()  # 防止警告

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 3000)


def get_option_list(stock, endDay, headerMessages, endHour):
    startT = '{} 22:30:00'.format(endDay)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = str(startT + datetime.timedelta(hours=6.5))
    timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    timeStamp = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    # print(timeStamp)
    headers = {
        'Host': 'option3.skytigris.cn',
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
    # try:
    url = r'https://option3.skytigris.cn/option/ab/{}?expiry={}000&skin=1&location=CHN&' \
          r'lang=zh_CN&deviceId=YOUR_DEVICE_ID&screenH=844&region=CHN&ch' \
          r'annel=modfut&vendor=AppStore&screenW=390&edition=full&appVer=8.0.7.0&os=iOS&keyfrom=Tig' \
          r'erBrokers.8.0.7.0.iPhone&platform=iOS&appName=TigerTradeLite&osVer=16.1&device_model=iPh' \
          r'one&account_id=446812&license=TBNZ&device=iPhone%2013&addInt' \
          r'erestTarget=1&needOld=1'.format(stock, timeStamp)
    data = requests.get(url, headers=headers, verify=False).json()
    df = data['new_coin_1h']
    df_call = pd.DataFrame(list(pd.DataFrame(df)[0]))
    # except:
    #     url = r'https://option1.skytigris.cn/option/ab/{}?expiry={}000&accoun' \
    #           r't_id=446812&screenW=390&channel=modfut&deviceId=YOUR_DEVICE_ID' \
    #           r'7668d1a1e5b91e9ce8b&os=iOS&skin=2&platform=iOS&appName=TigerTradeLite' \
    #           r'&vendor=AppStore&edition=full&lang=zh_CN&location=CHN&region=CHN&devi' \
    #           r'ce=iPhone%2013&device_model=iPhone&screenH=844&' \
    #           r'addInterestTarget=2&needOld=2'.format(stock, timeStamp)
    #     new_coin_1h = requests.get(url, headers=headers, verify=False).json()
    #     df = new_coin_1h['new_coin_1h']
    #     df_call = pd.DataFrame(list(pd.DataFrame(df)[0]))
    # print(new_coin_1h)

    df_put = pd.DataFrame(list(pd.DataFrame(df)[1]))
    # print(df_call)
    for i in ['multiplier',
              'volatility',
              'openInt',
              'preOpenInt',
              'lastTimestamp',
              'ratesBonds',
              'dividePrice',
              # 'askPrice', 'bidPrice',
              # 'askSize', 'bidSize',
              'right',
              'change']:
        del df_call[i]
        del df_put[i]
    df_call.rename(columns={'latestPrice': 'c_latestPrice',
                            'volume': 'c_volume',
                            'preClose': 'c_preClose'}, inplace=True)
    df_put.rename(columns={'latestPrice': 'p_latestPrice',
                           'volume': 'p_volume',
                           'preClose': 'p_preClose'}, inplace=True)
    # 将两个股票按时间索引进行横向拼接
    df = pd.merge(df_put, df_call, how='right', on='strike')
    df = df[['strike', 'c_preClose', 'p_preClose', 'c_latestPrice', 'p_latestPrice', 'c_volume', 'p_volume']]
    df["strike"] = df["strike"].astype(float)
    # print(df)
    return df


if __name__ == '__main__':
    # t = pd.datetime.now()
    the_headerMessages = [
        'Stock/8.0.70 (iPhone; iOS 16.1; Scale/3.00) tigerbrokers',
        'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlRjR0pVVWhIcm4wZVBvOFJ2WEo5Y1dSTzYwVmw5SiIsImlzcyI6IkdMT0JBTCJ9.Us-YuN57goi5EpQxpsMauwqa4YGABLA3JlMReatBjS-zx-lJH1S2pDDmQ6CySi0JFjp5TWY_NOQXaxYp052isw'

    ]
    df = get_option_list("QQQ", '2022-01-03', the_headerMessages, 5)
    print(df)
