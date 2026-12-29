from option_strategies.data_gather.gather_option_trades import gather_oneStock_allOption
from option_strategies.data_gather.gather_stock_tick_tencent import getStockTrades_tencent
from option_strategies.data_gather.gather_stock_tick_sina import getStockTrades_sina
from option_strategies.data_gather.gather_stock_tick_tiger1m import getStockTrades_tiger1m
import pandas as pd
import datetime
import urllib3

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def gather(buyDay, endDay, endHour, headerMessages):
    week = datetime.datetime.strptime(buyDay, "%Y-%m-%d").weekday() + 1
    # 每日成交的
    stock_list = ['SPY', 'QQQ']
    gapPrice_list = [1, 1]
    if week == 1 or week == 3 or week == 5:
        # 1、3、5成交的
        stock_list += ['IWM']
        gapPrice_list += [1]
        if week == 5:
            '''周五成交类每周检查gap！！！！！！！！'''
            stock_list += ['TSLA', 'NVDA', 'AAPL', 'AMZN']
            gapPrice_list += [2.5, 5, 2.5, 1]
            stock_list += ['AMD', 'MSFT', 'META']
            gapPrice_list += [1, 2.5, 2.5]
    print(stock_list)
    allSt_allOp_failList = []
    for num in range(len(stock_list)):
        # 爬取期权
        oneSt_allOp_failList = gather_oneStock_allOption(stock_list[num], gapPrice_list[num], buyDay,
                                                         endDay, endHour, headerMessages)
        allSt_allOp_failList.append(oneSt_allOp_failList)
        # 爬取股票
        # getStockTrades_tencent(change_rate_list[num], buyDay, endHour)
        getStockTrades_sina(stock_list[num], buyDay, endHour)
        getStockTrades_tiger1m(stock_list[num], buyDay, headerMessages)

    print('所有期权爬取失败：')
    print(allSt_allOp_failList)


if __name__ == '__main__':
    '''变量区'''
    the_buyDay = '2023-08-25'
    the_endDay = the_buyDay
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTMxMDkyMzIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWDZTM3RseUJwT0ZsdXh2b3I2M1J0M3hPQ0RGRTh6In0.S27q1SCdSbtfIGr9Eaw4iAS69YNzPzUYS5EOpKT3dtqXF4umS-JlM4S3eYusvt5xB5XiRNy8_wS38in2fBNHWQ'
                          ]
    the_endHour = 4
    gather(the_buyDay, the_endDay, the_endHour, the_headerMessages)
