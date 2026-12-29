import pandas as pd
import requests
import time
import datetime
import urllib3
import threading
from queue import Queue

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def get_oneOption_dayK(endDay, endHour, stock, strikePrice, right, headerMessages, q=Queue()):
    startT = '{} {}:00:00'.format(endDay, int(endHour) + 8)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = str(startT + datetime.timedelta(hours=0))
    timeArrays = time.strptime(endT, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    # print(endT)
    # print(timeStamps)
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'option1.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'Authorization': Authorization}
    stock_url = 'https://option1.skytigris.cn/option/kline/{}?expiry={}000&strike={}' \
                '&right={}&beginTime=-1&endTime=-1&limit=5&period=day&device=Windows&osVer=Win%2010.0' \
                '&os=Windows&platform=desktop-win&appVer=8.11.0.0&version=8.11.0.0&' \
                'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
                'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
                'appName=TigerTrade&uuid=3505197790115727'.format(stock, timeStamps, strikePrice, right)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['items']
    df = pd.DataFrame(df)
    # print(df)
    df = df[-2:]
    df = df.reset_index(drop=True)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        otherStyleTime = str(otherStyleTime)[:-2]
        newTime = '{}00'.format(otherStyleTime)
        newTimeList0.append(newTime)  # 将转化好的时间装进一个列表里
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    df['time'] = df['time'].astype('str')
    # print(df)
    # 需要融合时修改
    df = df[-1:]
    df['name'] = stock
    df = df[['close', 'high', 'name']]
    # print(df)
    q.put(df)


def tidy_optionDK_to_df(df, endDay, endHour, headerMessages):
    q = Queue()
    threads = []
    stock_list = list(df['name'])
    right_list = list(df['signal'])
    strike_list = []
    for index, row in df.iterrows():
        if row['signal'] == 'call':
            strike = row['Strike_c2']
            openPrice = df.loc[index, 'xOpen'] = row['c2_XO']
        else:
            strike = row['Strike_p2']
            openPrice = df.loc[index, 'xOpen'] = row['p2_XO']
        strike_list.append(strike)
        goalPrice = (1 + row['goalRate']) * openPrice
        goalPrice = float(str(goalPrice).split('.')[0] + '.' + str(goalPrice).split('.')[1][:2])
        df.loc[index, 'goalPrice'] = goalPrice

    for i in range(len(stock_list)):
        threads.append(threading.Thread(target=get_oneOption_dayK, args=(endDay, endHour, stock_list[i], strike_list[i],
                                                                         right_list[i], headerMessages, q)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_list)):
        result.append(q.get())
    dfx = pd.DataFrame()
    for i in range(len(stock_list)):
        dfx = dfx.append(result[i])
    # print(dfx)
    df = pd.merge(df, dfx)
    # print(df)
    return df


if __name__ == '__main__':
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-06-28'
    the_endDay = '2023-06-28'
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    get_oneOption_dayK(the_endDay, the_endHour, 'SPY', 436.0, 'call', the_headerMessages)
