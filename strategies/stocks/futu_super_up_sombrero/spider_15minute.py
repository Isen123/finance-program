import json
import pandas as pd
import requests
import time
import urllib3

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def spider_15minute_1part(stock, endT, headerMessages):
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
                "period": "15min",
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
    return df


def spider_15minute_2part(stock, headerMessages):
    df1 = spider_15minute_1part(stock, -1, headerMessages)
    endT = str(df1.iloc[0]['time'])
    endT = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    endT = int(time.mktime(endT))
    endT = '{}000'.format(str(endT))
    #若长度不足则不用获取第二段
    try:
        df2 = spider_15minute_1part(stock, endT, headerMessages)
        df = pd.concat([df2, df1], axis=0)
    except:
        df = df1
    df = df.reset_index(drop=True)
    # print(df)
    return df


if __name__ == '__main__':
    '''变量区'''
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjI1NjQ2NDgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWVY4MmVyM3d3aTVuSjdTYjVJbmEzWWtUbWFncjhNIn0.EtmrTLCZqyWMzR0iefc_nwwAOXuFcMA7-juwfNmthVT-7SgP20czkCvUHena4Z1Z3-J85RslEZb2AAvx7u1GYg'
    ]
    spider_15minute_2part('DXYZ', the_headerMessages)
