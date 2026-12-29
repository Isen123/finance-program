import json
import pandas as pd
import requests
import time
import urllib3
import os
import datetime
import math
from option_strategies.straddle_option.spider.spider_stock_dayK import get_stock_day_tiger


urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def analyse_option(stock, year, month, day, direction, strike):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPri'
                     r'ce_stratege\WS_data\option_trades_data\{}\{}\{}\{}\{}-{}.0'
                     .format(stock, year, int(month), int(day), direction, strike))
    # print(df)
    min_list = []
    for index, row in df.iterrows():
        min = row['time'][:16]
        if min not in min_list:
            min_list.append(min)
    # print(min_list)
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    df_min = pd.DataFrame()
    for min in min_list:
        start = datetime.datetime.strptime('{}:00'.format(min), '%Y-%m-%d %H:%M:%S')
        end = datetime.datetime.strptime('{}:59'.format(min), '%Y-%m-%d %H:%M:%S')
        dfP = df[df['time'] >= start]
        dfP = dfP[end >= dfP['time']]
        max = dfP['price'].max()
        mini = dfP['price'].min()
        open_price = dfP.iloc[0]['price']
        dfx = pd.DataFrame(data=[['{}:00'.format(min), open_price, max, mini]])
        df_min = pd.concat([df_min, dfx], ignore_index=True)

    direct = direction[:1]
    df_min.rename(columns={0: 'time', 1: '{}Open'.format(direct),
                           2: '{}High'.format(direct), 3: '{}Low'.format(direct)}, inplace=True)
    return df_min


def analyse_1st_1day(stock, year, month, day, deltaNum, sucRate, df_st):
    try:
        st_open = df_st[df_st['time'] == '{}-{}-{} 13:00:00'.format(year, month, day)]['open'].iloc[0]
    except:
        st_open = df_st[df_st['time'] == '{}-{}-{} 12:00:00'.format(year, month, day)]['open'].iloc[0]
    st_open_strike = int(st_open)
    call_strike = st_open_strike + deltaNum
    put_strike = st_open_strike - deltaNum
    call_option = analyse_option(stock, year, month, day, 'call', call_strike)
    put_option = analyse_option(stock, year, month, day, 'put', put_strike)
    df = pd.merge(call_option, put_option, how='right', on='time')
    cOpen = df.iloc[0]['cOpen']
    pOpen = df.iloc[0]['pOpen']
    cClose = df.iloc[-1]['cOpen']
    pClose = df.iloc[-1]['pOpen']
    # print(cOpen, pOpen)
    for index, row in df.iterrows():
        df.loc[index, 'cGain'] = row['cHigh'] / cOpen
        df.loc[index, 'cLoss'] = row['cLow'] / cOpen
        df.loc[index, 'pGain'] = row['pHigh'] / pOpen
        df.loc[index, 'pLoss'] = row['pLow'] / pOpen

    df['callGet'] = (df['cGain'] + df['pLoss']) / 2
    df['putGet'] = (df['pGain'] + df['cLoss']) / 2
    for index, row in df.iterrows():
        if row['callGet'] > row['putGet']:
            df.loc[index, 'get'] = df.loc[index, 'callGet']
        else:
            df.loc[index, 'get'] = df.loc[index, 'putGet']
    maxRate = round(df['get'].max(), 3)
    # print(maxRate)
    # print(cClose, cOpen, pClose, pOpen)
    if math.isnan(cClose):
        cClose = 0
    if math.isnan(pClose):
        pClose = 0
    closeGet = round((cClose / cOpen + pClose / pOpen) / 2, 3)
    # print(closeGet)
    #计算成功时间
    successT = 0
    for index, row in df.iterrows():
        if row['get'] >= sucRate:
            successT = str(row['time'])[11:]
            break
    #划定时间分界
    t1 = df.iloc[0]['time'][:13]
    t1 = datetime.datetime.strptime('{}:30:00'.format(t1), '%Y-%m-%d %H:%M:%S')
    t2 = t1 + pd.Timedelta(hours=0.5)
    t3 = t1 + pd.Timedelta(hours=1.5)
    t4 = t1 + pd.Timedelta(hours=2.5)
    t5 = t1 + pd.Timedelta(hours=3.5)
    # print(t1, t2, t3, t4, t5)
    # #按分解划分df片段
    df['time'] = pd.to_datetime(df['time'])
    df.set_index('time', inplace=True)
    # print(df)
    df1 = df[t1:t2 - pd.Timedelta(minutes=1)]
    df2 = df[t2:t3 - pd.Timedelta(minutes=1)]
    df3 = df[t3:t4 - pd.Timedelta(minutes=1)]
    df4 = df[t4:t5 - pd.Timedelta(minutes=1)]
    # print(df1, df2, df3, df4)
    #前半小时
    maxRate1 = round(df1['get'].max(), 3)
    # t1get = round((df1.iloc[0]['cOpen'] / cOpen + df1.iloc[0]['pOpen'] / pOpen) / 2, 3)
    #22-23点（夏令时）
    maxRate2 = round(df2['get'].max(), 3)
    t2get = round((df2.iloc[0]['cOpen'] / cOpen + df2.iloc[0]['pOpen'] / pOpen) / 2, 3)
    #23-0点（夏令时）
    maxRate3 = round(df3['get'].max(), 3)
    t3get = round((df3.iloc[0]['cOpen'] / cOpen + df3.iloc[0]['pOpen'] / pOpen) / 2, 3)
    #0-1点（夏令时）
    maxRate4 = round(df4['get'].max(), 3)
    t4get = round((df4.iloc[0]['cOpen'] / cOpen + df4.iloc[0]['pOpen'] / pOpen) / 2, 3)

    #建造df
    if int(day) <= 9:
        day = '0{}'.format(day)
    dfx_data = [['{}-{}-{}'.format(year, month, day), pOpen, closeGet, maxRate,
                 maxRate1, maxRate2, maxRate3, maxRate4, successT, t2get, t3get, t4get, ]]
    dfx = pd.DataFrame(
        dfx_data,
        columns=['time', 'pOp{}'.format(deltaNum), 'endR{}'.format(deltaNum), 'maxR{}'.format(deltaNum),
                 '{}maxR{}'.format(str(t1)[11:13], deltaNum), '{}maxR{}'.format(str(t2)[11:13], deltaNum),
                 '{}maxR{}'.format(str(t3)[11:13], deltaNum), '{}maxR{}'.format(str(t4)[11:13], deltaNum),
                 '{}sucT{}'.format(sucRate, deltaNum), '{}opR{}'.format(str(t2)[11:13], deltaNum),
                 '{}opR{}'.format(str(t3)[11:13], deltaNum), '{}opR{}'.format(str(t4)[11:13], deltaNum), ])

    # print(dfx)
    return dfx


def analyse_1st_1month(stock, year, month, sucRate):
    df_st = get_stock_day_tiger(stock, the_headerMessages)
    # print(df_st)
    # 整理日期
    date_list = []
    for root, dirs, files in os.walk(r"C:\Users\17720\Desktop\python\financial engineer\Futu\optio"
                                     r"n_strategies\weightPrice_stratege\WS_data\option_trades_d"
                                     r"ata\{}\{}\{}".format(stock, year, int(month))):
        for i in dirs:
            date_list.append(int(i))
    date_list = sorted(date_list)
    delta_list = [2, 3]
    #对日期、strike进行嵌套遍历分析
    df = pd.DataFrame()

    for day in date_list:
        if int(day) <= 9:
            day = '0{}'.format(day)
        print('分析{}-{}-{}'.format(year, month, day))
        df_delta = pd.DataFrame([['{}-{}-{}'.format(year, month, day)]], columns=['time'])
        for delta in delta_list:
            dfx = analyse_1st_1day(stock, year, month, day, delta, sucRate, df_st)
            df_delta = pd.merge(df_delta, dfx, how='right', on='time')
        df = pd.concat([df, df_delta], ignore_index=True)
    #删除非必要变量
    for delta in delta_list:
        del df['pOp{}'.format(delta)], df['endR{}'.format(delta)]
    print(df)
    # #分析各种算法下的累计收益率
    # for delta in delta_list:
    #     addUp22ED = 1
    #     for index, row in df.iterrows():
    #         if row['sucT{}'.format(delta)] != 0:
    #             suc_time = datetime.datetime.strptime(row['sucT{}'.format(delta)], '%Y-%m-%d %H:%M:%S')
    #             qualify_time = datetime.datetime.strptime('{} 22:00:00'.format(row['time']), '%Y-%m-%d %H:%M:%S')
    #             if suc_time < qualify_time:
    #                 addUp22ED = addUp22ED * (sucRate - 0.03)
    #             else:
    #                 addUp22ED = addUp22ED * (row['t22R{}'.format(delta)] - 0.03)
    #         else:
    #             addUp22ED = addUp22ED * (row['t22R{}'.format(delta)] - 0.03)
    #         df.loc[index, 'addUp22ED{}'.format(delta)] = addUp22ED
    #
    # print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjM0MTc4MzAsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieFNsMmtLUHNUVWZiU1BWcWpZdzdDeHprM2ZNOEZBIn0.9zSA-lpwcN0FDCDVRcbCYP8u7F6ieiRkiWt5KfRBQvbyjwgw9yMSG7CLjWvQ5McOCwLshCXFaJqDffCEZL-x0w'
    ]
    # analyse_option('QQQ', '2023', '03', '28', 'call', 311)
    # the_df = get_stock_day_tiger('QQQ', the_headerMessages)
    # analyse_1st_1day('QQQ', '2023', '03', '28', 2, 1.2, the_df)
    analyse_1st_1month('QQQ', '2023', '03', 1.2)

    # for i in range(3, 9):
    #     for ra in [1.2, 1.5]:
    #         print('------------------------{}月  r{}'.format(i, ra))
    #         analyse_1st_1month('SPY', '2023', '0{}'.format(i), ra)
