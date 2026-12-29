import pandas as pd
import requests
import datetime
import urllib3
import threading
from queue import Queue
import time

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def spider_one_stockTrades(stock, buyDay, endHour, headerMessages, q=Queue()):
    endT = '{} {}:31:00'.format(buyDay, endHour + 17)
    endT = datetime.datetime.strptime(endT, "%Y-%m-%d %H:%M:%S")
    print('正在爬取{}的开盘一分钟...'.format(stock))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    headers = {
        'Host': 'hq.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'Authorization': Authorization
    }
    stock_url = r'https://hq.skytigris.cn/stock_info/trade_tick/{}?symbol={}&beginIndex={}&' \
                r'endIndex={}&limit=10000&needStat=1&includeHourTrading=true&device=Windows&' \
                r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
                r'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
                r'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
                r'appName=TigerTrade&uuid=3505197790115727'.format(stock, stock, 0, 10000)
    print(stock_url)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['items']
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
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    print('{}开盘trades过滤前：')
    print(df)
    df = df[endT > df['time']]
    df['amount'] = df['volume'] * df['price']
    df['total_amount'] = df['amount'].cumsum()
    df['total_volume'] = df['volume'].cumsum()
    ave = df.iloc[-1]['total_amount'] / df.iloc[-1]['total_volume']
    print(df)
    print('{}开盘一分钟均价：{}'.format(stock, ave))
    q.put([stock, ave])
    return ave


def spider_all_stockTrades(stock_list, buyDay, endHour, headerMessages):
    q = Queue()
    threads = []
    for i in range(len(stock_list)):
        threads.append(
            threading.Thread(target=spider_one_stockTrades, args=(stock_list[i], buyDay, endHour, headerMessages, q)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_list)):
        result.append(q.get())
    df_ave1 = pd.DataFrame(result)

    columns_list = ['name', 'ave1']
    df_ave1.columns = columns_list
    # print(df_ave1)
    return df_ave1


if __name__ == '__main__':
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-07-17'
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    # spider_one_stockTrades('SPY', the_buyDay, the_endHour, the_headerMessages, q=Queue())
    spider_all_stockTrades(the_stock_list, the_buyDay, the_endHour, the_headerMessages)
