import pandas as pd
import urllib3
import os
import datetime
from stock.tiger_stock_1d import get_stock_day_tiger

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

"""
2.02版本新增对2023数据一键分析能力
2.03将strike列表变量改为初始输入类型的变量,更换了股票开盘价取整法，将cOp列入最终列表，更新了手续费计算方式，
本版本更新至5s级刻度，新增夏令时冬令时通用性,新增盘中买入和灵活时长功能，全面整理更新了数据库
"""


def analyse_option(stock, buyDay, endDay, direction, strike, st_sec_open, sectionMin):
    year = buyDay[:4]
    month = buyDay[5:7]
    day = buyDay[8:10]
    # print(year,month,day)
    # print(year)
    if int(year) > 2023:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_data'
                         r'base\data\option\tick\{}\{}\month_{}\day_{}\{}_end\{}-{}.0'
                         .format(stock, year, int(month), int(day), endDay, direction, strike))
    else:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_dat'
                         r'abase\data\option\tick\{}\{}\{}\{}\{}-{}.0'
                         .format(stock, year, int(month), int(day), direction, strike))
    # print(df)
    #计算交易起止时间
    start_hour = df.iloc[0]['time'][11:13]
    start_time = datetime.datetime.strptime('{} {}:30:00'.format(buyDay, start_hour), '%Y-%m-%d %H:%M:%S')
    end_time = start_time + pd.Timedelta(hours=6.5)
    # 遍历分割df
    df['time'] = pd.to_datetime(df['time'])
    df_s5 = pd.DataFrame()
    start = start_time
    end = start + pd.Timedelta(seconds=4)
    while True:
        if start >= end_time:
            break
        dfP = df[df['time'] >= start]
        dfP = dfP[end >= dfP['time']]
        # print(start, end)
        # print(dfP)
        max = dfP['price'].max()
        mini = dfP['price'].min()
        #循环拼接法
        try:
            open_price = dfP.iloc[0]['price']
            close_price = dfP.iloc[-1]['price']
            dfx = pd.DataFrame(data=[[start, open_price, max, mini, close_price]])
            df_s5 = pd.concat([df_s5, dfx], ignore_index=True)
        except:
            pass
        start = start + pd.Timedelta(seconds=5)
        end = end + pd.Timedelta(seconds=5)

    direct = direction[:1]
    df_s5.rename(columns={0: 'time', 1: '{}Open'.format(direct), 2: '{}High'.format(direct),
                          3: '{}Low'.format(direct), 4: '{}Close'.format(direct)}, inplace=True)
    df_s5 = df_s5[st_sec_open <= df_s5['time']]
    #美东时间
    df_s5['time'] = df_s5['time'] - pd.Timedelta(hours=12)
    #截取片段
    st_sec_open = datetime.datetime.strptime(st_sec_open, '%Y-%m-%d %H:%M:%S')
    st_sec_end = st_sec_open + pd.Timedelta(minutes=sectionMin)
    df_s5 = df_s5[df_s5['time'] >= st_sec_open]
    df_s5 = df_s5[df_s5['time'] < st_sec_end]
    # print(df_s5)
    return df_s5


def analyse_1st_1day_calculate_rate(df, sucRate):
    cOpen = df.iloc[0]['cOpen']
    pOpen = df.iloc[0]['pOpen']
    cClose = df.iloc[-1]['cOpen']
    pClose = df.iloc[-1]['pOpen']
    # print(cOpen, pOpen, cClose, pClose)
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
    return cOpen, pOpen, successT, maxRate, closeGet


def analyse_1st_1day_circulate_merge(stock, buyDay, endDay, df_stock1m, deltaNum, sectionMin, part_start):
    # 根据时间分界循环操作
    st_sec_open = df_stock1m[df_stock1m['time'] == part_start]['open'].iloc[0]
    # 计算strike取法
    # print(st_sec_open)
    open_decimal = st_sec_open - int(st_sec_open)
    # print(open_decimal)
    if open_decimal >= 0.75 or open_decimal <= 0.25:
        if open_decimal > 0.75:
            st_open_strike = int(st_sec_open) + 1
        else:
            st_open_strike = int(st_sec_open)
        call_strike = st_open_strike + deltaNum
        put_strike = st_open_strike - deltaNum
    else:
        st_open_strike = int(st_sec_open)
        call_strike = st_open_strike + deltaNum
        put_strike = st_open_strike - deltaNum + 1
    # print(st_open_strike, call_strike, put_strike)
    # 获取期权df并合并
    call_option = analyse_option(stock, buyDay, endDay, 'call', call_strike, part_start, sectionMin)
    put_option = analyse_option(stock, buyDay, endDay, 'put', put_strike, part_start, sectionMin)
    df = pd.merge(call_option, put_option, how='right', on='time')
    df = df.dropna(how='any')
    df = df.reset_index(drop=True)
    # print(call_option)
    # print(put_option)
    # print(df)
    return df


def analyse_1st_1day(stock, buyDay, endDay, deltaNum, sucRate, strategyMin, sectionMin, start_time):
    year = int(buyDay[:4])
    month = int(buyDay[5:7])
    day = int(buyDay[8:10])
    # 划定时间分界
    secT_list = []
    section_num = int(strategyMin / sectionMin)
    partT = start_time
    for i in range(0, section_num):
        secT_list.append(str(partT))
        partT = partT + pd.Timedelta(minutes=sectionMin)
    # print(secT_list)
    #读取stock分钟级df
    df_stock1m = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\data\stock\1m'
                             r'in\year_{}\month_{}_fast\p0\{}'.format(year, month, stock))
    #构建df
    df = pd.DataFrame([[buyDay]], columns=['time'])
    for part_start in secT_list:
        dfx = analyse_1st_1day_circulate_merge(stock, buyDay, endDay, df_stock1m, deltaNum, sectionMin, part_start)
        # print(dfx)
        data_list = analyse_1st_1day_calculate_rate(dfx, sucRate)
        # print(data_list)
        hourMin = part_start[11:16].replace(':', '')
        # print(hourMin)
        df.loc[0, '{}cOp'.format(hourMin)] = data_list[0]
        df.loc[0, '{}pOp'.format(hourMin)] = data_list[1]
        df.loc[0, '{}sucT'.format(hourMin)] = data_list[2]
        df.loc[0, '{}maxR'.format(hourMin)] = data_list[3]
        df.loc[0, '{}cloR'.format(hourMin)] = data_list[4]

    print(df)
    return df


def analyse_1st_1month(stock, year, month, delta_list, sucRate, strategyMin, sectionMin):
    #获取vix
    print('分析{}-{},suc{}'.format(year, month, sucRate))
    # df_st_1d = get_stock_day_tiger(stock, the_headerMessages)
    # print(df_st_1d)
    df_vix = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\AAA_datab'
                         r'ase\data\stock\15min\year_{}_fast\p0\VIX'.format(year))
    # print(df_vix)
    # 整理日期
    date_list = []
    if int(year) >= 2024:
        for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\dat'
                               r'a\option\tick\{}\{}\month_{}'.format(stock, year, int(month))):
            # print(name)
            date_list.append(int(name[4:]))
    else:
        for name in os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\AAA_database\da'
                               r'ta\option\tick\{}\{}\{}'.format(stock, year, int(month))):
            # print(name)
            date_list.append(int(name))
    date_list = sorted(date_list)
    # print(date_list)
    # 对日期进行遍历分析
    df = pd.DataFrame()
    for day in date_list:
        # 整理日期形式
        if int(day) <= 9:
            day = '0{}'.format(day)
        buyDay = '{}-{}-{}'.format(year, month, day)
        endDay = buyDay
        # 计算开盘时间是冬令时还是夏令时时间
        df_st_1d = get_stock_day_tiger(stock, the_headerMessages)
        try:
            st_day_open_time = df_st_1d[df_st_1d['time'] == '{} 13:00:00'.format(buyDay)]['time'].iloc[0]
        except:
            st_day_open_time = df_st_1d[df_st_1d['time'] == '{} 12:00:00'.format(buyDay)]['time'].iloc[0]
        st_start_time = datetime.datetime.strptime('{}'.format(st_day_open_time), '%Y-%m-%d %H:%M:%S')
        start_time = st_start_time + pd.Timedelta(hours=-2.5)
        print('分析{}-{}-{}'.format(year, month, day))
        #将vix开盘时间的股价填入df中
        # vixT = '{}-{}-{} 21:30:00'.format(year, month, day)
        vixOp = df_vix[df_vix['time'] == str(start_time)]['open'].iloc[0]
        df_delta = pd.DataFrame([[buyDay, vixOp]], columns=['time', 'vixOp'])
        # print(df_delta)
        for delta in delta_list:
            dfx = analyse_1st_1day(stock, buyDay, endDay, delta, sucRate, strategyMin, sectionMin, start_time)
            df_delta = pd.merge(df_delta, dfx, how='right', on='time')
        df = pd.concat([df, df_delta], ignore_index=True)

    #22卖出法（夏令时）
    # for delta in delta_list:
    #     addUp22ED = 1
    #     one_option_fee = 1.165
    #     for index, row in df.iterrows():
    #         broker_fee = (one_option_fee / row['cOp{}'.format(delta)] +
    #                       one_option_fee / row['pOp{}'.format(delta)]) / 200
    #         if row['vixOp'] >= 30:
    #             pass
    #         elif str(row['{}sucT{}'.format(sucRate, delta)])[:2] == '21':
    #             addUp22ED = addUp22ED * (sucRate - broker_fee)
    #         else:
    #             addUp22ED = addUp22ED * (row['22opR{}'.format(delta)] - broker_fee)
    #         df.loc[index, 'addUp22ED{}'.format(delta)] = addUp22ED
    print(df)


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MzI4ODgxODksImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWGhKYVFuNEY0T1J1N3FKMHpkcVdSaWloRHAwYlZ6In0.bTBB8AVIktJF1sp3J1J5yihFfr-Ewd42l_L8glcGrGFnT8dzbFSX9MB0f8H3nxtBVrg5rnM18fCGQF5o1VbrOQ'
    ]
    the_delta_list = [1]
    # analyse_option('QQQ', '2023-03-28', '2023-03-28',
    #                'call', 308,'2023-03-28 10:00:00')
    # the_df = get_stock_day_tiger('QQQ', the_headerMessages)
    # analyse_1st_1day('QQQ', '2023-03-28', '2023-03-28',
    #                  2, 1.2, 90, 30, ')
    analyse_1st_1month('QQQ', '2024', '11', the_delta_list,
                       1.2, 60, 30)

    # for m in range(3, 9):
    #     analyse_1st_1month('QQQ', '2023', '0{}'.format(m), 1.4)

'''
参考维度：时间，合格收益率，delta距离
'''
