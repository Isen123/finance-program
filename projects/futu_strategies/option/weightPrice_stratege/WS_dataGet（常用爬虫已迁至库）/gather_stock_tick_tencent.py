import pandas as pd
import requests
import time
import datetime
import urllib3
from copy import deepcopy
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def getStockTrades_part(stock, goal_index, buyDay):
    headers = {
        'Host': 'proxy.finance.qq.com',
        'Accept': '*/*',
        'Connection': 'keep-alive',
        'User-Agent': 'QQStock/10.8.0 (iPad; iOS 16.3.1; Scale/2.00)',
        'Accept-Language': 'zh-Hans-CN;q=1, en-GB;q=0.9',
        'Referer': 'http: // zixuanguapp.finance.qq.com',
        'Accept - Encoding': 'gzip, deflate'}
    stock_url = r'https://proxy.finance.qq.com/cgi/cgi-bin/detail/' \
                r'all?code=us{}&start={}&count=100&direction=old' \
                r'&g_openid=YOUR_OPENID&_appName=ios&_dev=iPad13,4&_devId=f8fd' \
                r'YOUR_ID&_appver=10.8.0&_ifChId=&_isChId=1&_osVer=16.3.1&openid=YOUR_OPENID' \
                r'iJrd0zwPdoErIohj8LcDLo&fskey=v0ba82b082164314021ffae3fef4df65&appid=wxcbc3ab3807acb685&' \
                r'access_token=&buildType=store&check=11&_idfa=&l' \
                r'ang=zh_HK&_ui=YOUR_ID'.format(stock, goal_index)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    data = data['new_coin_1h']['details']
    data = list(reversed(data))
    # print(new_coin_1h)
    df = pd.DataFrame()
    list_index = 0
    for i in data:
        df.loc[list_index, 'time'] = i.split('/')[1]
        df.loc[list_index, 'price'] = i.split('/')[2]
        df.loc[list_index, 'volume'] = i.split('/')[4]
        list_index += 1
    for index, row in df.iterrows():
        df.loc[index, 'time'] = buyDay + ' ' + row['time']
    # print(df)
    return df


def getStockTrades_tencent(stock, buyDay, endHour):
    endT = '{} {}:00:00'.format(buyDay, endHour + 12)
    endT = datetime.datetime.strptime(endT, "%Y-%m-%d %H:%M:%S")
    # print(endT)
    data_index = 100
    df = pd.DataFrame()
    while True:
        dfx = getStockTrades_part(stock, data_index, buyDay)
        print('{}片段：'.format(stock))
        print(dfx)
        df = df.append(dfx)
        # print('合成段：')
        # print(df)
        data_index += 100
        lastT = df.iloc[-1]['time']
        lastT = datetime.datetime.strptime(lastT, "%Y-%m-%d %H:%M:%S")
        if lastT >= endT:
            break
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    df = df[endT > df['time']]
    df = df.reset_index(inplace=False, drop=True)
    df['time'] = df['time'] + datetime.timedelta(hours=12)
    print('{}结果：'.format(stock))
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_ga' \
          r'ther\stock_tick_data(tencent)\{}\{}\{}'.format(stock, year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


'''变量区'''
the_endDay = '2023-06-23'
the_buyDay = '2023-06-23'
if __name__ == '__main__':
    the_endHour = 4
    # getStockTrades_tencent('QQQ', the_buyDay, the_endHour, the_headerMessages)
    getStockTrades_tencent('SPY', the_buyDay, the_endHour)
    # change_rate_list = ['SPY', 'QQQ']
    # for the_stock in change_rate_list:
    #     getStockTrades_tencent(the_stock, the_buyDay, the_endHour)
