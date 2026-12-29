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


def getStockTrades_part(stock, end_index):
    headers = {
        'Host': 'quotes.sina.com.cn',
        'Accept': '*/*',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'User-Agent': 'sinafinance__6.27.0__iOS__4686e2de48712fddd35c311b4599f7fca7dc0067__16.5.1__iPad Pro 4 (11-inch) ',
        'Accept-Language': 'zh-CN,zh-Hans;q=0.9',
        'SN - REQID': '16878632723689cdf3fb04608'
    }
    stock_url = r'https://quotes.sina.com.cn/us/api/openapi.php/US_TransactionService.detail?' \
                r'flag=1&size=1000&symbol={}&transid={}'.format(stock, end_index)
    print(stock_url)
    data = requests.get(stock_url, headers=headers, verify=False).json()
    df = data['result']['new_coin_1h']
    df = pd.DataFrame(df)
    if not df.empty:
        df = df.iloc[::-1]
        df.rename(columns={'ticktime': 'time'}, inplace=True)
        df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
        df['time'] = df['time'] + pd.Timedelta(hours=12)
    # print(df)
    return df


def getStockTrades_sina(stock, buyDay, endHour, minLong=0):
    startT = '{} {}:30:00'.format(buyDay, endHour + 17)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    if minLong == 0:
        endT = startT + datetime.timedelta(hours=6.5)
    else:
        endT = startT + datetime.timedelta(minutes=int(minLong))
    print(startT, endT)
    # 第0段处理(确定正确的初始index）
    end_index = 1000
    while True:
        df = getStockTrades_part(stock, end_index)
        print(df)
        if df.empty:
            print('空文件，增加index')
            end_index += 1000
        else:
            break
    # 中间段处理
    while True:
        end_index += 999
        lastT = df.iloc[-1]['time']
        # print(lastT, endT)
        if lastT > endT:
            break
        else:
            dfx = getStockTrades_part(stock, end_index)
            # 没有盘后交易，但是已经完结的情况
            if dfx.iloc[-1]['transid'] == df.iloc[-1]['transid']:
                break
            else:
                print('添加{}片段：'.format(stock))
                print(dfx)
                df = df.append(dfx)
    # 单独处理最后999条
    df0 = df[0:-999]
    df1 = df[-999:]
    df1 = df1[df0.iloc[-1]['transid'] < df1['transid']]
    print('{}末尾999处理后片段：'.format(stock))
    print(df1)
    df = df0.append(df1)
    # 去除多余部分
    df = df[endT > df['time']]
    df = df.reset_index(inplace=False, drop=True)
    print('最终结果：')
    print(df)
    # 计算保存时间
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_ga' \
          r'ther\stock_tick_data(sina)\{}\{}\{}'.format(stock, year, month)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}'.format(way, day), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    '''变量区'''
    the_endDay = '2023-07-15'
    the_buyDay = '2023-07-15'
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    the_endHour = 4
    # df0 = getStockTrades_part('SPY', 2000)
    # print(df0)
    getStockTrades_sina('TSLA', the_buyDay, the_endHour)
