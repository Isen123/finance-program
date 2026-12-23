import pandas as pd
import requests
import matplotlib.pyplot as plt
from datetime import datetime
import matplotlib.dates as mdates
import os
import time
from urllib.request import urlopen

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 30)


def spider_kline(period, stock, limit=1000):
    url = r'https://www.okx.com/priapi/v5/market/candles?instId={}&bar={}&after=&limit={}'.format(stock, period, limit)
    headers = {
        'Host': 'www.okex.com',
        'Connection': 'keep-alive',
        'sec-ch-ua': '" Not A;Brand";v="99", "Chromium";v="101", "Google Chrome";v="101"',
        'timeout': '10000',
        # 'ftID': '5210537262670.011ea10339ec1e764dd7e3d53708da3505541.1010L8o0.1294AD863C2A8B51',
        'x-cdn': 'https://static.okx.com',
        'devId': '1f32938a-2d84-4efe-8b8f-fdbe0dff7304',
        'Accept-Language': 'zh-CN',
        'sec-ch-ua-mobile': '?0',
        'Authorization': 'eyJhbGciOiJIUzUxMiJ9.eyJqdGkiOiJleDExMDE2NTM5MzI2MDgxMDEwRTdBQzQxMDJFQ0Y0RUZCakVaWCIsInVpZCI6IkJLQmoybFUvOGI2Szd5Y2kxdkIxVHc9PSIsInN0YSI6MCwibWlkIjoiQktCajJsVS84YjZLN3ljaTF2QjFUdz09IiwiaWF0IjoxNjU0MDQ3NTg0LCJleHAiOjE2NTQ2NTIzODQsImJpZCI6MCwiZG9tIjoid3d3Lm9reC5jb20iLCJpc3MiOiJva2NvaW4iLCJzdWIiOiIyODA4OEI0MTFENUQxNzNEQUEwQ0JFQkQwN0I0MEM2MCJ9.8UDqFWLZXiLVPzOUwHsLMWfuW8DNQhHvkhYyQtH47M-suzpsD-vV2TYWDYVfklncdJfDnQpY-ZAVlyk3e9oxeQ',
        'Accept': 'application/json',
        'x-utc': '8',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/101.0.4951.41 Safari/537.36',
        'App-Type': 'web',
        'sec-ch-ua-platform': '"Windows"',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        # 'Referer': 'https://www.okx.com/trade-futures/btc-usdt-220603',
        'Accept-Encoding': 'gzip, deflate, br',
        'Cookie': 'locale=zh_CN; defaultLocale=zh_CN; _gcl_au=2.2.393613187.1653932437; _ga=GA1.2.1147936164.1653932438; _gid=GA1.2.653522196.1653932438; u_ip=Mi41Ni4xNDkuNzg; first_ref=https%3A%2F%2Fwww.okex.com%2F; G_ENABLED_IDPS=google; isLogin=2; u_pid=D6D6lm9rEC5jB70; amp_56bf9d=wcHRk4K3Sc1J5XGZzsPZ3v.eEhwYU1hYVlyZ3FlSXArOHdZS3k2Zz09..1g4eemcru.1g4eev26l.16.0.16',
    }
    data = requests.get(url, headers=headers, verify=False).json()
    df = data['new_coin_1h']
    df = pd.DataFrame(df)
    df.rename(columns={0: 'time',
                       1: 'open',
                       2: 'high',
                       3: 'low',
                       4: 'close'
                       }, inplace=True)
    df = df[['time', 'open', 'high', 'close', 'low']]
    for index, row in df.iterrows():
        timeStamp = int(str(df.loc[index, 'time'])[:10])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        df.loc[index, 'time'] = otherStyleTime
    df = df.iloc[::-1]
    df = df.reset_index(inplace=False, drop=True)
    # print(df)
    return df


if __name__ == '__main__':
    result=spider_kline('1H', 'BTC-USDT-220624')
    print(result)
