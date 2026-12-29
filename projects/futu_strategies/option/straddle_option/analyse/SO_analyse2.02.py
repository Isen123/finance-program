import pandas as pd
import urllib3
import os
import datetime
import math
from option_strategies.straddle_option.spider.spider_stock_dayK import get_stock_day_tiger

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

"""
本版本新增对2023数据一键分析能力
"""


def analyse_option(stock, buyDay, endDay, direction, strike):
    year = buyDay[:4]
    month = buyDay[5:7]
    day = buyDay[8:10]
    # print(year,month,day)
    # print(year)
    if int(year) > 2023:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\straddle_opti'
                         r'on\data\{}\{}\month_{}\day_{}\{}_end\{}-{}.0'
                         .format(stock, year, int(month), int(day), endDay, direction, strike))
    else:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_strat'
                         r'ege\WS_data\option_trades_data\{}\{}\{}\{}\{}-{}.0'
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
    # print(df_min)
    return df_min


def analyse_1st_1day(stock, buyDay, endDay, deltaNum, sucRate, df_st):
    year = buyDay[:4]
    month = buyDay[5:7]
    day = buyDay[8:10]
    try:
        st_open = df_st[df_st['time'] == '{}-{}-{} 13:00:00'.format(year, month, day)]['open'].iloc[0]
    except:
        st_open = df_st[df_st['time'] == '{}-{}-{} 12:00:00'.format(year, month, day)]['open'].iloc[0]
    st_open_strike = int(st_open)
    call_strike = st_open_strike + deltaNum
    put_strike = st_open_strike - deltaNum
    call_option = analyse_option(stock, buyDay, endDay, 'call', call_strike)
    put_option = analyse_option(stock, buyDay, endDay, 'put', put_strike)
    df = pd.merge(call_option, put_option, how='right', on='time')
    df.fillna(0, inplace=True)
    # print(df)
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
    closeGet = round((cClose / cOpen + pClose / pOpen) / 2, 3)
    # print(closeGet)
    # 计算成功时间
    successT = 0
    for index, row in df.iterrows():
        if row['get'] >= sucRate:
            successT = str(row['time'])[11:]
            break
    # print(df)
    # 划定时间分界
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
    # 前半小时
    maxRate1 = round(df1['get'].max(), 3)
    # t1get = round((df1.iloc[0]['cOpen'] / cOpen + df1.iloc[0]['pOpen'] / pOpen) / 2, 3)
    # 22-23点（夏令时）
    maxRate2 = round(df2['get'].max(), 3)
    t2get = round((df2.iloc[0]['cOpen'] / cOpen + df2.iloc[0]['pOpen'] / pOpen) / 2, 3)
    # 23-0点（夏令时）
    maxRate3 = round(df3['get'].max(), 3)
    t3get = round((df3.iloc[0]['cOpen'] / cOpen + df3.iloc[0]['pOpen'] / pOpen) / 2, 3)
    # 0-1点（夏令时）
    maxRate4 = round(df4['get'].max(), 3)
    t4get = round((df4.iloc[0]['cOpen'] / cOpen + df4.iloc[0]['pOpen'] / pOpen) / 2, 3)
    # 建造df
    dfx_data = [['{}-{}-{}'.format(year, month, day), cOpen, pOpen, closeGet, maxRate,
                 maxRate1, maxRate2, maxRate3, maxRate4, successT, t2get, t3get, t4get, ]]
    dfx = pd.DataFrame(
        dfx_data,
        columns=['time', 'cOp{}'.format(deltaNum), 'pOp{}'.format(deltaNum),
                 'endR{}'.format(deltaNum), 'maxR{}'.format(deltaNum),
                 '{}maxR{}'.format(str(t1)[11:13], deltaNum), '{}maxR{}'.format(str(t2)[11:13], deltaNum),
                 '{}maxR{}'.format(str(t3)[11:13], deltaNum), '{}maxR{}'.format(str(t4)[11:13], deltaNum),
                 '{}sucT{}'.format(sucRate, deltaNum), '{}opR{}'.format(str(t2)[11:13], deltaNum),
                 '{}opR{}'.format(str(t3)[11:13], deltaNum), '{}opR{}'.format(str(t4)[11:13], deltaNum), ])
    # print(dfx)
    return dfx


def analyse_1st_1month(stock, year, month, sucRate):
    #判断冬令时与夏令时（待开发）
    #获取股票
    print('分析{}-{},suc{}'.format(year, month, sucRate))
    df_st = get_stock_day_tiger(stock, the_headerMessages)
    # print(df_st)
    df_vix = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\stradd'
                         r'le_option\data\VIX15m\{}'.format(year))
    # print(df_vix)
    # 整理日期
    date_list = []
    if int(year) >= 2024:
        for name in os.listdir(r"C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\stradd"
                               r"le_option\data\{}\{}\month_{}".format(stock, year, int(month))):
            # print(name)
            date_list.append(int(name[4:]))
    else:
        for name in os.listdir(r"C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s"
                               r"tratege\WS_data\option_trades_data\{}\{}\{}".format(stock, year, int(month))):
            # print(name)
            date_list.append(int(name))
    date_list = sorted(date_list)
    # print(date_list)
    delta_list = [2]
    # 对日期、strike进行嵌套遍历分析
    df = pd.DataFrame()
    for day in date_list:
        if int(day) <= 9:
            day = '0{}'.format(day)
        print('分析{}-{}-{}'.format(year, month, day))
        buyDay = '{}-{}-{}'.format(year, month, day)
        endDay = buyDay
        #将vix开盘时间的股价填入df中
        vixT = '{}-{}-{} 21:30:00'.format(year, month, day)
        vixOp = df_vix[df_vix['time'] == vixT]['open'].iloc[0]
        df_delta = pd.DataFrame([[buyDay, vixOp]], columns=['time', 'vixOp'])
        # print(df_delta)
        for delta in delta_list:
            dfx = analyse_1st_1day(stock, buyDay, endDay, delta, sucRate, df_st)
            df_delta = pd.merge(df_delta, dfx, how='right', on='time')
        df = pd.concat([df, df_delta], ignore_index=True)
    # 删除非必要变量
    for delta in delta_list:
        del df['endR{}'.format(delta)]
    #22卖出法（夏令时）
    for delta in delta_list:
        addUp22ED = 1
        for index, row in df.iterrows():
            if row['vixOp'] >= 30:
                pass
            elif str(row['{}sucT{}'.format(sucRate, delta)])[:2] == '21':
                addUp22ED = addUp22ED * (sucRate - 0.01)
            else:
                addUp22ED = addUp22ED * (row['22opR{}'.format(delta)] - 0.01)
            df.loc[index, 'addUp22ED{}'.format(delta)] = addUp22ED
    print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3Mjc0MDI4OTgsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiNVhQMWdOSXJaT2E2RHlYWUVwb2h0S0ppbnlvNlNmIn0.1ZTeU7gyN_8XXSOzYQ1W1zs_GUC-RYX4XZjrhHtP-u8W8Ek3k1L_ShxV80lMeNYu0uzFmogw4W6tB5kN_JdsLQ'
    ]
    # analyse_option('QQQ', '2024-08-05', '2024-08-05', 'call', 447)
    # the_df = get_stock_day_tiger('QQQ', the_headerMessages)
    # analyse_1st_1day('QQQ', '2024-08-09', '2024-08-09', 2, 1.2, the_df)
    analyse_1st_1month('QQQ', '2024', '09', 1.2)

    # for m in range(3, 9):
    #     analyse_1st_1month('QQQ', '2023', '0{}'.format(m), 1.4)

'''
参考维度：时间，收益率
'''
