import pandas as pd
import datetime
from copy import deepcopy
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 35)


# def oneDay_SPYQQQ_analyse(buyDay):
#     df_SPY = oneDay_oneStock_analyse_allMin('SPY', buyDay, database, 1)
#     df_QQQ = oneDay_oneStock_analyse_allMin('QQQ', buyDay, database, 1)
#     print(df_SPY)
#     print(df_QQQ)
#     df_SPY.rename(columns={
#         'CP1': 'SPY_CP1', 'CCP1': 'SPY_CCP1', 'c2XHvXO': 'SPY_c2XHvXO',
#         'p2XHvXO': 'SPY_p2XHvXO', 'c2YHvXO': 'SPY_c2YHvXO', 'p2YHvXO': 'SPY_p2YHvXO'
#     }, inplace=True)
#     df_SPY = df_SPY[['day', 'SPY_CP1', 'SPY_CCP1', 'SPY_c2XHvXO', 'SPY_p2XHvXO', 'SPY_c2YHvXO', 'SPY_p2YHvXO']]
#     df_QQQ.rename(columns={
#         'CP1': 'QQQ_CP1', 'CCP1': 'QQQ_CCP1', 'c2XHvXO': 'QQQ_c2XHvXO',
#         'p2XHvXO': 'QQQ_p2XHvXO', 'c2YHvXO': 'QQQ_c2YHvXO', 'p2YHvXO': 'QQQ_p2YHvXO'
#     }, inplace=True)
#     df_QQQ = df_QQQ[['QQQ_CP1', 'QQQ_CCP1', 'QQQ_c2XHvXO', 'QQQ_p2XHvXO', 'QQQ_c2YHvXO', 'QQQ_p2YHvXO']]
#     df = pd.concat([df_SPY, df_QQQ], axis=1)
#     print(df)
#     return df


# def SPYQQQ_month_circulate(year, month):
#     # 整理日期
#     date_list = []
#     day_list = []
#     for root, dirs, files in os.walk(r"C:\Users\17720\Desktop\python\financial engineer\Futu\option_strat"
#                                      r"egies\data_gather\stock_tick_data(tencent)\SPY\{}\{}".format(year, month)):
#         for file in files:
#             day_list.append(file)
#     day_list = [int(x) for x in day_list]
#     day_list = sorted(day_list)
#     if int(month) < 10:
#         month = '0' + month
#     for day in day_list:
#         day = str(day)
#         if int(day) < 10:
#             day = '0' + day
#         date = '{}-{}-{}'.format(year, month, day)
#         date_list.append(date)
#     print(date_list)
#
#     df = pd.DataFrame()
#     for buyDay in date_list:
#         dfx = oneDay_SPYQQQ_analyse(buyDay)
#         df = df.append(dfx)
#     df = df.reset_index(inplace=False, drop=True)
#     print('{}最终df：')
#     print(df)
#     return df


def oneDay_oneStock_analyse_allMin(stock, buyDay, database, gapPrice):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df_stock = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_gather\stoc'
                           r'k_tick_data({})\{}\{}\{}\{}'.format(database, stock, year, month, day))
    # print(df_stock)
    # 估算开始时间
    start_hour = df_stock.iloc[0]['time'][11:13]
    startT = '{} {}:30:00'.format(buyDay, start_hour)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT1 = startT + datetime.timedelta(minutes=1)
    endT5 = startT + datetime.timedelta(minutes=5)
    # endT10 = startT + datetime.timedelta(minutes=10)
    # endT30 = startT + datetime.timedelta(minutes=30)
    df_stock['time'] = pd.to_datetime(df_stock['time'], format="%Y-%m-%d %H:%M:%S")
    df1 = df_stock[df_stock['time'] < endT1]
    df5 = df_stock[df_stock['time'] < endT5]
    # df10 = df_stock[df_stock['time'] < endT10]
    # df30 = df_stock[df_stock['time'] < endT30]
    df = pd.DataFrame()
    dfRow1 = clean_options_to_stockDF(stock, buyDay, df1, gapPrice, endT1, 1)
    # dfRow5 = clean_options_to_stockDF(stock, buyDay, df5, gapPrice, endT5, 5)
    # dfRow10 = clean_options_to_stockDF(stock, buyDay, df10, gapPrice, endT10, 10)
    # dfRow30 = clean_options_to_stockDF(stock, buyDay, df30, gapPrice, endT30, 30)
    df = df.append(dfRow1)
    # df = df.append(dfRow5)
    # df = df.append(dfRow10)
    # df = df.append(dfRow30)
    print(df)
    dfDay = {
        'day': [t], 'CP1': [df.iloc[0]['CP']], 'CCP1': [df.iloc[0]['CCP']],
        'c2XHvXO': [df.iloc[0]['c2XHvXO']], 'c2YHvXO': [df.iloc[0]['c2YHvXO']], 'c2YHvYO': [df.iloc[0]['c2YHvYO']],
        'c2YLdXO': [df.iloc[0]['c2YLdXO']], 'c2YOdXO': [df.iloc[0]['c2YOdXO']],
        'p2XHvXO': [df.iloc[0]['p2XHvXO']], 'p2YHvXO': [df.iloc[0]['p2YHvXO']], 'p2YHvYO': [df.iloc[0]['p2YHvYO']],
        'p2YLdXO': [df.iloc[0]['p2YLdXO']], 'p2YOdXO': [df.iloc[0]['p2YOdXO']],
    }
    dfDay = pd.DataFrame(dfDay)
    print(dfDay)
    return dfDay


def clean_oneOption(stock, buyDay, right, strike, endT1):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\op'
                     r'tion_strategies\data_gather\option_trades_'
                     r'new_coin_1h\{}\{}\{}\{}\{}-{}'.format(stock, year, month, day, right, strike))
    df['time'] = pd.to_datetime(df['time'], format="%Y-%m-%d %H:%M:%S")
    # print(df)
    # 按照买入时间将df分为x和y段
    dfx = deepcopy(df[df['time'] < endT1])
    dfy = deepcopy(df[df['time'] >= endT1])
    # 计算两段的开盘价
    openX = (dfx.iloc[0]['price'] + dfx.iloc[1]['price']) / 2
    openY = (dfx.iloc[-1]['price'] + dfx.iloc[-2]['price']) / 2
    # 计算每段最高价
    xHigh = dfx['price'].max()
    yHigh = dfy['price'].max()
    allHigh = df['price'].max()
    # 计算极限收益率
    XHvXO = round(xHigh / openX - 1, 3)
    YHvXO = round(yHigh / openX - 1, 3)
    YHvYO = round(yHigh / openY - 1, 3)
    # 计算期权考察阶段的均价
    dfx['amount'] = dfx['volume'] * dfx['price']
    dfx['total_amount'] = dfx['amount'].cumsum()
    dfx['total_volume'] = dfx['volume'].cumsum()
    average_price = round(dfx.iloc[-1]['total_amount'] / dfx.iloc[-1]['total_volume'], 5)
    # 计算y段卖出前的最低价
    dfy = dfy.reset_index(drop=True)
    goalPrice = (1 + goalRate) * openX
    goalIndex = 0
    for index, row in dfy.iterrows():
        if row['price'] > goalPrice:
            goalIndex = index
            break
    dfy = dfy[0:goalIndex]
    if dfy.empty:
        lowY = 0
    else:
        lowY = dfy['price'].min()
    # 其他比率
    YLdXO = round(lowY / openX - 1, 3)
    YOdXO = round(openY / openX - 1, 3)
    print('{}-{}-{}'.format(stock, right, strike))
    print(yHigh, openX)
    return average_price, XHvXO, YHvXO, YHvYO, YLdXO, YOdXO, openX


def clean_options_to_stockDF(stock, buyDay, dfx, gapPrice, endT, klineMin):
    dfx = deepcopy(dfx)
    dfx['amount'] = dfx['volume'] * dfx['price']
    dfx['total_amount'] = dfx['amount'].cumsum()
    dfx['total_volume'] = dfx['volume'].cumsum()
    # print(dfx)
    average_price = dfx.iloc[-1]['total_amount'] / dfx.iloc[-1]['total_volume']
    strike_c1 = float("%.1f" % (average_price - average_price % gapPrice)) + 1 * gapPrice
    strike_c2 = float("%.1f" % (average_price - average_price % gapPrice)) + 2 * gapPrice
    strike_c3 = float("%.1f" % (average_price - average_price % gapPrice)) + 3 * gapPrice
    strike_p1 = float("%.1f" % (average_price - average_price % gapPrice)) - 0 * gapPrice
    strike_p2 = float("%.1f" % (average_price - average_price % gapPrice)) - 1 * gapPrice
    strike_p3 = float("%.1f" % (average_price - average_price % gapPrice)) - 2 * gapPrice
    # print(average_price)
    # print(strike_c2, strike_c3, strike_p2, strike_p3)
    c1ave, c1XHvXO, c1YHvXO, c1YHvYO, c1YLdXO, c1YOdXO, c1XO = clean_oneOption(stock, buyDay, 'call', strike_c1, endT)
    c2ave, c2XHvXO, c2YHvXO, c2YHvYO, c2YLdXO, c2YOdXO, c2XO = clean_oneOption(stock, buyDay, 'call', strike_c2, endT)
    c3ave, c3XHvXO, c3YHvXO, c3YHvYO, c3YLdXO, c3YOdXO, c3XO = clean_oneOption(stock, buyDay, 'call', strike_c3, endT)
    p1ave, p1XHvXO, p1YHvXO, p1YHvYO, p1YLdXO, p1YOdXO, p1XO = clean_oneOption(stock, buyDay, 'put', strike_p1, endT)
    p2ave, p2XHvXO, p2YHvXO, p2YHvYO, p2YLdXO, p2YOdXO, p2XO = clean_oneOption(stock, buyDay, 'put', strike_p2, endT)
    p3ave, p3XHvXO, p3YHvXO, p3YHvYO, p3YLdXO, p3YOdXO, p3XO = clean_oneOption(stock, buyDay, 'put', strike_p3, endT)
    average_weight = (average_price + 2 * gapPrice - strike_c2) / gapPrice
    # c2级别计算
    call_average_weighPrice = round(c3ave * average_weight + c2ave * (1 - average_weight), 3)
    put_average_weighPrice = round(p2ave * average_weight + p3ave * (1 - average_weight), 3)
    averageCP = round(call_average_weighPrice / put_average_weighPrice, 3)
    # c1级别计算
    close_call_average_weighPrice = c2ave * average_weight + c1ave * (1 - average_weight)
    close_put_average_weighPrice = p1ave * average_weight + p2ave * (1 - average_weight)
    # print(close_call_average_weighPrice / close_put_average_weighPrice)
    close_averageCP = round(close_call_average_weighPrice / close_put_average_weighPrice, 3)
    # print(close_averageCP)
    dataRow = {
        # 'klineMin': [klineMin],
        'day': [buyDay], 'CP': [averageCP], 'CCP': [close_averageCP],
        'c2XHvXO': [c2XHvXO], 'c2YHvXO': [c2YHvXO], 'c2YHvYO': [c2YHvYO], 'c2YLdXO': [c2YLdXO], 'c2YOdXO': [c2YOdXO],
        'p2XHvXO': [p2XHvXO], 'p2YHvXO': [p2YHvXO], 'p2YHvYO': [p2YHvYO], 'p2YLdXO': [p2YLdXO], 'p2YOdXO': [p2YOdXO],
        'ave': [average_price],
        # 'c2strike': [strike_c2],
        'c1XO': [c1XO], 'c1H~': [c1YHvXO], 'c2XO': [c2XO], 'c2H~': [c2YHvXO], 'c3XO': [c3XO], 'c3H~': [c3YHvXO],
        'p1XO': [p1XO], 'p1H~': [p1YHvXO], 'p2XO': [p2XO], 'p2H~': [p2YHvXO], 'p3XO': [p3XO], 'p3H~': [p3YHvXO],
    }

    dfRow = pd.DataFrame(dataRow)
    # print(dfRow)
    return dfRow


def oneDay_oneStock_analyse_oneMinFast(stock, buyDay, database, gapPrice):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df_stock = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_gather\stoc'
                           r'k_tick_data({})\{}\{}\{}\{}'.format(database, stock, year, month, day))
    # print(df_stock)
    # 估算开始时间
    start_hour = df_stock.iloc[0]['time'][11:13]
    startT = '{} {}:30:00'.format(buyDay, start_hour)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT1 = startT + datetime.timedelta(minutes=1)
    df_stock['time'] = pd.to_datetime(df_stock['time'], format="%Y-%m-%d %H:%M:%S")
    df1 = df_stock[df_stock['time'] < endT1]
    dfRow1 = clean_options_to_stockDF(stock, buyDay, df1, gapPrice, endT1, 1)
    print(dfRow1)
    return dfRow1


def oneStock_month_circulate(stock, year, month, gapPrice, database):
    # 整理日期
    date_list = []
    day_list = []
    for root, dirs, files in os.walk(r"C:\Users\17720\Desktop\python\financial engineer\Futu\option_strat"
                                     r"egies\data_gather\stock_tick_data({})\{}\{}\{}".format(database,
                                                                                              stock, year, month)):
        for file in files:
            day_list.append(file)
    day_list = [int(x) for x in day_list]
    day_list = sorted(day_list)
    if int(month) < 10:
        month = '0' + month
    for day in day_list:
        day = str(day)
        if int(day) < 10:
            day = '0' + day
        date = '{}-{}-{}'.format(year, month, day)
        date_list.append(date)
    print(date_list)
    # 将按日期计算的每日row整合到一个df中
    df = pd.DataFrame()
    for buyDay in date_list:
        dfx = oneDay_oneStock_analyse_oneMinFast(stock, buyDay, database, gapPrice)
        df = df.append(dfx)
    df = df.reset_index(inplace=False, drop=True)
    print('{}最终df：'.format(stock))
    print(df)
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\we' \
          r'ightPrice_stratege\analyse\1m_analyse_data\{}\{}'.format(stock, year)
    try:
        os.makedirs(way)
    except:
        pass
    month = int(month)
    df.to_csv(r'{}\{}'.format(way, month), index=False, encoding='utf-8-sig')
    return df


if __name__ == '__main__':
    the_buyDay = '2023-07-14'
    # tiger1m,tencent,sina
    the_database = 'sina'
    goalRate = 0.5
    print(the_database)
    # oneDay_SPYQQQ_analyse(the_buyDay)
    # clean_oneOption('QQQ', the_buyDay, 'call', 356.0, '2023-06-22 21:31:00')
    # 日循环==============================================================
    # oneDay_oneStock_analyse_oneMinFast('SPY', the_buyDay, the_database, 2.5)
    # 月循环==============================================================
    copy_df = oneStock_month_circulate('QQQ', '2023', '7', 1, the_database)
    copy_df.to_csv(r'C:\Users\17720\Desktop\copyDF.csv', index=False, encoding='utf-8-sig')
