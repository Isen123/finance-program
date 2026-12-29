import pandas as pd
from spider_singleStock_dayKline import get_singleStock_dayKline
# from spider_singleOption_dayKline import get_singleOption_dayKline
from spider_singleOption_dayTrades import get_singleOption_dayTrades
from spider_singleOption_list import get_option_list
import os
import datetime
import urllib3

from spider_cp_list import calculate_cp

urllib3.disable_warnings()

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 7)


# def save_tomorrow_ystCloseBuy(stock, endDay, headerMessages, endHour=5, autoSaveDay=True):
#     df_StockDayKLine = get_singleStock_dayKline(stock)
#     option_list = get_option_list(stock, endDay, headerMessages,endHour)
#     option_list = option_list.sort_values(by=['strike'], ascending=1)  # 确保strike升序排序
#     print(df_StockDayKLine)
#     # print(option_list)
#     '''计算昨收买入期权的行权价'''
#     # p是虚值期权，n是实值期权
#     todClosePrice = df_StockDayKLine.iloc[-1]['close']
#     for index, row in option_list.iterrows():
#         if row['strike'] > todClosePrice:
#             todClose_index = index
#             break
#     todClosePut_p1 = option_list.loc[todClose_index - 1, 'strike']
#     todCloseCall_p1 = option_list.loc[todClose_index, 'strike']
#     todClosePut_p2 = option_list.loc[todClose_index - 2, 'strike']
#     todCloseCall_p2 = option_list.loc[todClose_index + 1, 'strike']
#     todClosePut_p3 = option_list.loc[todClose_index - 3, 'strike']
#     todCloseCall_p3 = option_list.loc[todClose_index + 2, 'strike']
#     todClosePut_n1 = option_list.loc[todClose_index, 'strike']
#     todCloseCall_n1 = option_list.loc[todClose_index - 1, 'strike']
#
#     tradingList = [todClosePut_p1, todCloseCall_p1, todClosePut_p2, todCloseCall_p2,
#                    todClosePut_p3, todCloseCall_p3, todClosePut_n1, todCloseCall_n1]
#     '''计算应该保存的日期
#     如果本交易日是末日期权，则保存下一endDay的数据'''
#     if autoSaveDay:
#         t = pd.datetime.now()
#         t = t + datetime.timedelta(days=-1)  # 未开盘 减1日
#         year = int(str(t).split()[0].split('-')[0])
#         month = int(str(t).split()[0].split('-')[1])
#         day = int(str(t).split()[0].split('-')[2])
#         open_time = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 29)
#         # 若已经开盘， 则不减日
#         if t >= open_time:
#             print('已开盘， 不减日')
#             year = int(str(t).split()[0].split('-')[0])
#             month = int(str(t).split()[0].split('-')[1])
#             day = int(str(t).split()[0].split('-')[2])
#     else:
#         # 收到保存的数据输入
#         year = int(str(autoSaveDay).split()[0].split('-')[0])
#         month = int(str(autoSaveDay).split()[0].split('-')[1])
#         day = int(str(autoSaveDay).split()[0].split('-')[2])
#     # tradingDay = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 29)
#
#     if str(day) == endDay[-2:]:
#         print('上一交易日{}为末日期权，正在保存下一期数据作为下一交易日的昨收买数据.........'.format(endDay))
#         while True:
#             endDay = datetime.datetime.strptime(endDay, "%Y-%m-%d")
#             endDay = str(endDay + datetime.timedelta(days=1))[:10]
#             try:
#                 get_singleOption_dayTrades(stock, endDay, 'call', todCloseCall_p1, endHour, headerMessages)
#                 break
#             except:
#                 pass
#         print('上一交易日为末日期权，已保存下一期{}数据作为下一交易日的昨收买数据！！！\n'.format(endDay))
#     '''爬取trades数据并保存'''
#     tradingIndex = 1
#     for strikePrice in tradingList:
#         if (tradingIndex % 2) == 0:
#             # print(tradingIndex)
#             # print('call')
#             direction = 'call'
#         else:
#             direction = 'put'
#         if tradingIndex == 1 or tradingIndex == 2:
#             PN = 'p1'
#         elif tradingIndex == 3 or tradingIndex == 4:
#             PN = 'p2'
#         elif tradingIndex == 5 or tradingIndex == 6:
#             PN = 'p3'
#         else:
#             PN = 'n1'
#         print('\n正在收集 {}股票 {}的 {}方向 {}行权价期权，收盘时'
#               '间为 {} 点......'.format(stock, endDay, direction, strikePrice, endHour))
#         df = get_singleOption_dayTrades(stock, endDay, direction, strikePrice, endHour, headerMessages)
#         print(df)
#         '''保存文件'''
#         way = r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option_hedge_str' \
#               r'ategy\strategy_analyse\{}_option_buyWay_data\{}\{}\{}\tomorrow_yestCl' \
#               r'oseBuy_tradesData'.format(stock, year, month, day)
#         try:
#             os.makedirs(way)
#         except:
#             pass
#         df.to_csv(r'{}\{}-{}'.format(way, direction, PN), index=False, encoding='utf-8-sig')
#         tradingIndex += 1


def tide_single_buyWay(stock, endDay, buyDay, put_strikePrice,
                       call_strikePrice, PN, endHour, headerMessages,):
    """
    endDay：交易期权的交割日
    buyDay：买入期权的日期
    autoSaveDay：做数据收集的日期
    """
    print('\nP行权价：{}， C行权价:{}， 买入时间：{}， 虚实值等级：{}'.format(put_strikePrice, call_strikePrice, buyDay, PN))

    dfCall = get_singleOption_dayTrades(stock, endDay, 'call', call_strikePrice, endHour, headerMessages)
    dfPut = get_singleOption_dayTrades(stock, endDay, 'put', put_strikePrice, endHour, headerMessages)
    dfCall.rename(columns={'open': 'Copen', 'close': 'Cclose', 'high': 'Chigh',
                           'low': 'Clow', 'volume': 'Cvolume'}, inplace=True)
    dfPut.rename(columns={'open': 'Popen', 'close': 'Pclose', 'high': 'Phigh',
                          'low': 'Plow', 'volume': 'Pvolume'}, inplace=True)
    df = pd.merge(dfCall, dfPut, how='right', on='time')
    df = df.dropna(axis=0, how='any')
    # 确定买入价
    Cstart_price = df.iloc[0]['Copen']
    Pstart_price = df.iloc[0]['Popen']

    print('P买入价：{}， C买入价：{}'.format(Pstart_price, Cstart_price))
    df['CHratio'] = round(100 * (df['Chigh'] - Cstart_price) / Cstart_price, 3)
    df['CLratio'] = round(100 * (df['Clow'] - Cstart_price) / Cstart_price, 3)
    df['PHratio'] = round(100 * (df['Phigh'] - Pstart_price) / Pstart_price, 3)
    df['PLratio'] = round(100 * (df['Plow'] - Pstart_price) / Pstart_price, 3)
    # put期权最低时call最高，反之亦然
    # 若call与put在盘中最大相加值为80%，在满仓位下，由于两方向各一半仓位，利润率最大为40%
    df['zipA'] = round((df['CHratio'] + df['PLratio']) / 2, 3)
    df['zipB'] = round((df['CLratio'] + df['PHratio']) / 2, 3)
    '''整理一个临时便捷df'''
    temporary_df = df
    del temporary_df['Copen']
    del temporary_df['Popen']
    del temporary_df['Cvolume']
    del temporary_df['Pvolume']
    print(temporary_df)

    '''保存文件'''
    # 若autoSaveDay是True则代表是自动储存的数据，对日期进行如下处理
    # if autoSaveDay:
    #     # 计算日期
    #     t = pd.datetime.now()
    #     t = t + datetime.timedelta(days=-1)  # 未开盘 减1日
    #     year = int(str(t).split()[0].split('-')[0])
    #     month = int(str(t).split()[0].split('-')[1])
    #     day = int(str(t).split()[0].split('-')[2])
    #     open_time = pd.datetime(int('{}'.format(year)), int('{}'.format(month)), int('{}'.format(day)), 21, 29)
    #     # 若已经开盘， 则不减日
    #     if t >= open_time:
    #         print('已开盘， 不减日')
    #         year = int(str(t).split()[0].split('-')[0])
    #         month = int(str(t).split()[0].split('-')[1])
    #         day = int(str(t).split()[0].split('-')[2])
    # else:
    year = int(str(buyDay).split()[0].split('-')[0])
    month = int(str(buyDay).split()[0].split('-')[1])
    day = int(str(buyDay).split()[0].split('-')[2])
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option_hedge_str' \
          r'ategy\strategy_analyse\{}_option_buyWay_data\{}\{}\{}\buyWays'.format(stock, year, month, day)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{} (tod-{}) (p{}-c{})'.format(way, endDay, PN, put_strikePrice,
                                                 call_strikePrice), index=False, encoding='utf-8-sig')


def circulate_allBuyWay(stock, endDay, buyDay, headerMessages, endHour):
    df_StockDayKLine = get_singleStock_dayKline(stock)
    option_list = get_option_list(stock, endDay, headerMessages, endHour)
    option_list = option_list.sort_values(by=['strike'], ascending=1)  # 确保strike升序排序
    print(df_StockDayKLine)
    # print(option_list)
    '''计算今开买入期权的行权价'''
    # p是虚值期权，n是实值期权
    todayOpenPrice = df_StockDayKLine.iloc[-1]['open']
    for index, row in option_list.iterrows():
        if row['strike'] > todayOpenPrice:
            todayOpen_index = index
            break
    todayOpenPut_p1 = option_list.loc[todayOpen_index - 1, 'strike']
    todayOpenCall_p1 = option_list.loc[todayOpen_index, 'strike']
    todayOpenPut_p2 = option_list.loc[todayOpen_index - 2, 'strike']
    todayOpenCall_p2 = option_list.loc[todayOpen_index + 1, 'strike']
    todayOpenPut_p3 = option_list.loc[todayOpen_index - 3, 'strike']
    todayOpenCall_p3 = option_list.loc[todayOpen_index + 2, 'strike']
    todayOpenPut_n1 = option_list.loc[todayOpen_index, 'strike']
    todayOpenCall_n1 = option_list.loc[todayOpen_index - 1, 'strike']

    tradingList = [[todayOpenPut_p1, todayOpenCall_p1], [todayOpenPut_p2, todayOpenCall_p2],
                   [todayOpenPut_p3, todayOpenCall_p3], [todayOpenPut_n1, todayOpenCall_n1]]
    tradingIndex = 0
    for tradingPair in tradingList:
        put_strikePrice = tradingPair[0]
        call_strikePrice = tradingPair[1]
        if tradingIndex == 0:
            PN = 'p1'
        elif tradingIndex == 1:
            PN = 'p2'
        elif tradingIndex == 2:
            PN = 'p3'
        elif tradingIndex == 3:
            PN = 'n1'
        else:
            break
        tradingIndex += 1
        tide_single_buyWay(stock, endDay, buyDay, put_strikePrice, call_strikePrice, PN, endHour, headerMessages)


'''变量区'''
the_headerMessages = [
    'Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
    'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlUzUXdHazdTNmZKUkJpTGtzcEdic3hudUV1Yml6dSIsImlzcyI6IkdMT0JBTCJ9.VFD-DNpWBliHGzpklhanx8ZXSBXcjX6Hzv5VgJ1ZzgebXbcd4uiHM38szKrA0aciSB_DVuFWVt6fW0OZu_fcig'
]
the_endHour = 5
the_endDay = '2023-02-13'  # 每天注意修改!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
the_buyDay = '2023-02-13'  # 每天注意修改!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

if __name__ == '__main__':
    '''每周五、周六早收集的昨日交易数据也是周五结束的末日期权，公司期权要收集'''
    year = int(str(the_buyDay).split()[0].split('-')[0])
    month = int(str(the_buyDay).split()[0].split('-')[1])
    day = int(str(the_buyDay).split()[0].split('-')[2])
    buyDay_weekdays = datetime.date(year, month, day).weekday() + 1
    if buyDay_weekdays == 5:
        allBuyWay_stock_list = ['SPY', 'QQQ', 'AAPL', 'TSLA', 'AMZN', 'META']
    else:
        allBuyWay_stock_list = ['SPY', 'QQQ']
    for the_stock in allBuyWay_stock_list:
        circulate_allBuyWay(the_stock, the_endDay, the_buyDay, the_headerMessages, the_endHour)

    # cp数据
    # calculate_cp(the_headerMessages)
