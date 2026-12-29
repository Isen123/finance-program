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


def spider_one_optionTrades(stock, endDay, strikePrice, right, endHour, NX, headerMessages, x=Queue()):
    startT0 = '{} {}:00:00'.format(endDay, int(endHour) + 8)
    timeArrays = time.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    timeStamps = int(time.mktime(timeArrays))
    UserAgent = headerMessages[0]
    Authorization = headerMessages[1]
    startT = datetime.datetime.strptime(startT0, "%Y-%m-%d %H:%M:%S")
    startT = startT + datetime.timedelta(hours=9.5)
    endT = startT + datetime.timedelta(minutes=1)
    # print(startT,endT)
    print('正在获取{}的{}-{}的trades数据...'.format(stock, strikePrice, right))
    '''版本更新后有User-Agent，Authorization两项需更新！！！！！！！！'''
    headers = {
        'Host': 'option1.skytigris.cn',
        'Content-Type': 'application/json;charset=UTF-8',
        'Accept': '*/*',
        'Accept-Encoding': 'deflate, gzip',
        'Connection': 'keep-alive',
        # 'User-Agent': UserAgent,
        'Authorization': Authorization
    }
    url = r'https://option3.skytigris.cn/option/trade/{}?expiry={}000&' \
          r'strike={}&right={}&beginIndex=-1&endIndex=-1&limit=1000000&needStat=0&device=Windows&' \
          r'osVer=Win%2010.0&os=Windows&platform=desktop-win&appVer=8.10.1.0&version=8.10.1.0&' \
          r'deviceId=YOUR_DEVICE_ID&screenH=1080&screenW=1920&lang=zh_CN&' \
          r'vendor=itiger&channel=PC&keyform=PC&location=CHN&edition=full&region=CHN&license=TBNZ&' \
          r'appName=TigerTrade&uuid=3505197790115727'.format(stock, timeStamps, strikePrice, right)
    data = requests.get(url, headers=headers, verify=False).json()
    # print(new_coin_1h)
    df = data['trades']
    df = pd.DataFrame(df)
    '''整理df,将时间戳转化为时间格式'''
    newTimeList0 = []
    for index, row in df.iterrows():
        timeStamp = int(str(row['time'])[:10])
        timeArray = time.localtime(timeStamp)
        otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        # 将转化好的时间装进一个列表里
        newTimeList0.append(otherStyleTime)
    # 将时间列表融合进dataframe
    df_newTime = pd.DataFrame(newTimeList0)
    df = pd.concat([df, df_newTime], axis=1)
    del df['time']
    df.rename(columns={0: 'time'}, inplace=True)
    '''去除盘后交易时间'''
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    # print(df)
    # print(endT)
    df = df[endT > df['time']]
    df['amount'] = df['volume'] * df['price']
    df['total_amount'] = df['amount'].cumsum()
    df['total_volume'] = df['volume'].cumsum()
    # print(df)
    option_ave = round(df.iloc[-1]['total_amount'] / df.iloc[-1]['total_volume'], 5)
    openX = (df.iloc[0]['price'] + df.iloc[1]['price']) / 2
    # print(openX)
    # print(df)
    # print(option_ave)
    x.put(['{}'.format(NX), option_ave, openX])
    # t = str(pd.datetime.now())[:19]
    # print('{}获取{}的{}开盘价：{}'.format(t, stock, NX, option_open_price))


def spider_oneSt_allOp(stock, endDay, stock_ave, gapPrice, endHour, headerMessages, y=Queue()):
    # 经验性直接加减算法（稳定性高）
    openStrike_c2 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) + 2 * gapPrice
    openStrike_c3 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) + 3 * gapPrice
    openStrike_p2 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) - 1 * gapPrice
    openStrike_p3 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) - 2 * gapPrice
    # CCP部分
    openStrike_c1 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) + 1 * gapPrice
    openStrike_p1 = float("%.1f" % (stock_ave - stock_ave % gapPrice)) - 0 * gapPrice
    strike_list = [openStrike_c2, openStrike_c3, openStrike_p2, openStrike_p3, openStrike_c1, openStrike_p1]
    x = Queue()
    threads = []
    for strikePrice in strike_list:
        if strike_list.index(strikePrice) == 0:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'call',
                                                                       endHour, 'c2', headerMessages, x)))
        elif strike_list.index(strikePrice) == 1:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'call',
                                                                       endHour, 'c3', headerMessages, x)))
        elif strike_list.index(strikePrice) == 2:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'put',
                                                                       endHour, 'p2', headerMessages, x)))
        elif strike_list.index(strikePrice) == 3:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'put',
                                                                       endHour, 'p3', headerMessages, x)))
        # 后面两个为CCP数据
        elif strike_list.index(strikePrice) == 4:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'call',
                                                                       endHour, 'c1', headerMessages, x)))
        elif strike_list.index(strikePrice) == 5:
            threads.append(
                threading.Thread(target=spider_one_optionTrades, args=(stock, endDay, strikePrice, 'put',
                                                                       endHour, 'p1', headerMessages, x)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(strike_list)):
        result.append(x.get())
    result = [stock, result]
    # print(result)
    y.put(result)
    return result


def spider_allSt_allOp(stock_list, endDay, stock_ave_list, gapPrice_list, endHour, headerMessages):
    q = Queue()
    threads = []
    for i in range(len(stock_list)):
        threads.append(threading.Thread(target=spider_oneSt_allOp,
                                        args=(stock_list[i], endDay, stock_ave_list[i],
                                              gapPrice_list[i], endHour, headerMessages, q)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()
    result = []
    for i in range(len(stock_list)):
        result.append(q.get())
    # print(result)
    df = pd.DataFrame()
    for i in range(len(stock_list)):
        dfx = result[i][1]
        dfx = pd.DataFrame(dfx)
        dfx = dfx.T
        columns_list = list(dfx.loc[0])
        dfx.columns = columns_list
        dfx = dfx.drop(0)
        c2_XO = dfx.loc[2, 'c2']
        p2_XO = dfx.loc[2, 'p2']
        dfx['c2_XO'] = c2_XO
        dfx['p2_XO'] = p2_XO
        dfx = dfx.drop(2)
        dfx['name'] = result[i][0]
        dfx['gapPrice'] = 1  # 临时方法
        # print(dfx)
        dfx = dfx[['name', 'c2', 'c3', 'p2', 'p3', 'c1', 'p1', 'gapPrice', 'c2_XO', 'p2_XO']]
        df = df.append(dfx)
    df = df.reset_index(drop=True)
    print(df)
    return df


if __name__ == '__main__':
    the_stock_ave_list = [441, 367]  # 临时使用
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-07-06'
    the_endDay = '2023-07-06'
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    # spider_oneSt_allOp('QQQ', the_endDay, 362.17, 1, the_endHour, the_headerMessages)
    spider_allSt_allOp(the_stock_list, the_endDay, the_stock_ave_list,
                       the_gapPrice_list, the_endHour, the_headerMessages)
