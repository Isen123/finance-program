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
                "endTime": "-1",
                "limit": "50000",
                "period": "day",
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
    # print(df)
    return df


def get_stock_day_tiger_all(headerMessages):
    df_list = pd.read_csv(r'C:\Users\17720\Desktop\python\financial enginee'
                          r'r\Futu\stock_strategies\super_up\SU_data\all_test\all_stock_name')
    print(df_list)
    file_list = []
    for i in range(34, 210):
        pageX = list(df_list[df_list.index == i].iloc[0])
        pageX = [x_ for x_ in pageX if x_ == x_]
        for st in pageX:
            print('page{}---------{}'.format(i, st))
            print("失败：{}".format(file_list))
            try:
                df_stock = get_stock_day_tiger(st, headerMessages)
                print(df_stock)
                # 创建文件夹
                way = (r'C:\Users\17720\Desktop\python\financial engineer\Fu'
                       r'tu\stock_strategies\super_up\SU_data\all_test\all_stock_dayK\p{}'.format(i))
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
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjUzMjYwNDksImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiNlRBanl5NjFhVjd5T09mUnVOOGtyQjBoMnpSaUJVIn0.fccAECrcmMM-wvRtoZ8VlXnByvcNlDKsdRppvrDGq6AgrWt-zNx2WGR4v-g3OjaJwZW1El2pHYtN9e0K20FzyA'
    ]
    # print(get_stock_day_tiger('WYTC', the_headerMessages))
    get_stock_day_tiger_all(the_headerMessages)
