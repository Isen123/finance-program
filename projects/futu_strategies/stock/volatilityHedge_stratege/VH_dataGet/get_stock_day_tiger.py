import json
import pandas as pd
import requests
import time
import urllib3
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def get_stock_day_tiger(stock, headerMessages):
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'hq.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        # 'Connection': 'keep-alive',
        'User-Agent': UserAgent,
        'Authorization': Authorization,
        # 'PermVersion': '1704792248724',
        # 'Content - Length': '277'
    }
    request_body = {
        "items": [
            {
                "beginTime": "-1",
                "endTime": "-1",
                "limit": "1100",
                "period": "day",
                "reqId": "US",
                "right": "br",  # 前复权
                "symbol": stock,
                "withAvg": False  # 不加均价
            }
        ]
    }

    stock_url = r'https://hq.skytigris.cn/stock_info/candle_stick/global/?device=Windows&' \
                r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.18.1.0&' \
                r'version=8.18.1.0&deviceId=YOUR_DEVICE_ID&' \
                r'screenH=1080&screenW=1920&lang=zh_CN&vendor=itiger&channel=PC&' \
                r'keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
                r'appName=TigerTrade&uuid=3505197790115727'
    # print(stock_url)
    data = requests.post(stock_url, data=json.dumps(request_body), headers=headers, verify=False).json()
    # print(new_coin_1h)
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
    del df['time'], df['amount']
    df.rename(columns={0: 'time'}, inplace=True)
    print(df)
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strate' \
          r'gies\volatilityHedge_stratege\VH_data'
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}_new'.format(way, stock), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjE1NTc0NjIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoicVFJelZjc2NuaERiVms1cE5uWHBaSnJpNTVxbHpzIn0.x-KShzaMf7mqZ78EPoPVHAECsCInLIm3S-eZ8c5pylW7uGqXuG_8pHqJLQaqkL4uT9DfBxMytKlBANIM3Z8Rsw'
                          ]
    # get_stock_day_tiger('UVXY', the_headerMessages)

    for stock in ['SVIX', 'UVIX', 'UVXY', 'VIXY']:
        get_stock_day_tiger(stock, the_headerMessages)
