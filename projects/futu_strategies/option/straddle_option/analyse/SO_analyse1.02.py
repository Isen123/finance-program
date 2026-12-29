import pandas as pd
import urllib3
import os
import datetime
import math
from option_strategies.straddle_option.spider.spider_stock_dayK import get_stock_day_tiger

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)


def analyse_option(stock, buyDay, endDay, direction, strike):
    year = buyDay[:4]
    month = buyDay[5:7]
    day = buyDay[8:10]
    # print(year,month,day)
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\straddle_opti'
                     r'on\data\{}\{}\month_{}\day_{}\{}_end\{}-{}.0'
                     .format(stock, year, int(month), int(day), endDay, direction, strike))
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
    # print(df)
    maxRate = df['get'].max()
    # print(maxRate)
    # print(cClose, cOpen, pClose, pOpen)
    if math.isnan(cClose):
        cClose = 0
    if math.isnan(pClose):
        pClose = 0
    # print(cClose,pClose)
    closeGet = (cClose / cOpen + pClose / pOpen) / 2
    # print(closeGet)
    #计算成功时间
    successT = 0
    for index, row in df.iterrows():
        if row['get'] >= sucRate:
            successT = str(row['time'])
            break
    #计算22点结束的收益
    df['time'] = pd.to_datetime(df['time'])
    t22 = '{}-{}-{} 22:00:00'.format(year, month, day)
    t22 = datetime.datetime.strptime(t22, '%Y-%m-%d %H:%M:%S')
    df22 = df[df['time'] >= t22]

    # print(df22)
    t22suc_call_close = df22.iloc[0]['cOpen']
    t22suc_put_close = df22.iloc[0]['pOpen']
    maxRate22 = df22['get'].max()

    t22get = round((t22suc_call_close / cOpen + t22suc_put_close / pOpen) / 2, 3)
    print(df)
    print(pOpen, round(maxRate, 3), round(closeGet, 3), successT, t22get, round(maxRate22, 3))
    return pOpen, round(maxRate, 3), round(closeGet, 3), successT, t22get, round(maxRate22, 3)


def analyse_1st_1month(stock, year, month, sucRate):
    df_st = get_stock_day_tiger(stock, the_headerMessages)
    # print(df_st)
    # 整理日期
    date_list = []
    for name in os.listdir(r"C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\stradd"
                           r"le_option\data\{}\{}\month_{}".format(stock, year, int(month))):
        # print(name)
        date_list.append(name[4:])
    # print(date_list)
    #对日期、strike进行嵌套遍历分析
    date_list = sorted(date_list)
    # print(date_list)
    delta_list = [3, 10]
    df = pd.DataFrame()
    for day in date_list:
        if int(day) <= 9:
            day = '0{}'.format(day)
        print('分析{}-{}-{}'.format(year, month, day))
        dfx_list = []
        dfx_list.append('{}-{}-{}'.format(year, month, day))
        buyDay = '{}-{}-{}'.format(year, month, day)
        endDay = buyDay
        for delta in delta_list:
            pOpen, maxRate, closeGet, successT, t22get, maxRate22 = analyse_1st_1day(stock, buyDay, endDay, delta,
                                                                                     sucRate, df_st)
            dfx_list.append(pOpen)
            dfx_list.append(maxRate)
            dfx_list.append(closeGet)
            dfx_list.append(successT)
            dfx_list.append(t22get)
            dfx_list.append(maxRate22)
        df = pd.concat([df, pd.DataFrame([dfx_list])], ignore_index=True)
    df.rename(columns={0: 'time'}, inplace=True)
    # delta_num = len(delta_list)
    i = 1
    #重命名
    for delta in delta_list:
        df.rename(columns={i * 6 - 5: 'pOpen{}'.format(delta), i * 6 - 4: 'maxR{}'.format(delta),
                           i * 6 - 3: 'cloR{}'.format(delta), i * 6 - 2: 'sucT{}'.format(delta),
                           i * 6 - 1: 't22R{}'.format(delta), i * 6: 'max22R{}'.format(delta)}, inplace=True)
        i += 1
    #分析各种算法下的累计收益率
    for delta in delta_list:
        addUp22ED = 1
        for index, row in df.iterrows():
            if row['sucT{}'.format(delta)] != 0:
                suc_time = datetime.datetime.strptime(row['sucT{}'.format(delta)], '%Y-%m-%d %H:%M:%S')
                qualify_time = datetime.datetime.strptime('{} 22:00:00'.format(row['time']), '%Y-%m-%d %H:%M:%S')
                if suc_time < qualify_time:
                    addUp22ED = addUp22ED * (sucRate - 0.03)
                else:
                    addUp22ED = addUp22ED * (row['t22R{}'.format(delta)] - 0.03)
            else:
                addUp22ED = addUp22ED * (row['t22R{}'.format(delta)] - 0.03)
            df.loc[index, 'addUp22ED{}'.format(delta)] = addUp22ED
    print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MjM0MTc4MzAsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieFNsMmtLUHNUVWZiU1BWcWpZdzdDeHprM2ZNOEZBIn0.9zSA-lpwcN0FDCDVRcbCYP8u7F6ieiRkiWt5KfRBQvbyjwgw9yMSG7CLjWvQ5McOCwLshCXFaJqDffCEZL-x0w'
    ]
    # analyse_option('QQQ', '2024-08-02', '2024-08-02', 'call', 460)
    the_df = get_stock_day_tiger('QQQ', the_headerMessages)
    analyse_1st_1day('QQQ', '2024-08-07', '2024-08-07', 3, 1.2, the_df)
    # analyse_1st_1month('QQQ', '2024', '08', 1.2)
