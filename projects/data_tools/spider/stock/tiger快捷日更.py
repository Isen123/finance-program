from tiger_stock_1m_weekUp_fast import spider_1minute_1stock
from tiger_stock_15m_yearUp_fast import spider_15minute_1stock
from tiger_option_tk_dayUp_fast import spider_1day_allStrike


if __name__ == '__main__':
    the_headerMessages = [
        'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE3MzI4ODgxODksImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoiWGhKYVFuNEY0T1J1N3FKMHpkcVdSaWloRHAwYlZ6In0.bTBB8AVIktJF1sp3J1J5yihFfr-Ewd42l_L8glcGrGFnT8dzbFSX9MB0f8H3nxtBVrg5rnM18fCGQF5o1VbrOQ'
    ]
    # 期权
    the_buyDay = '2024-11-25'
    for endDay in [the_buyDay, '2024-11-26', '2024-11-27', '2024-11-29', '2024-12-02']:
        for st in ['QQQ', 'SPY']:
            spider_1day_allStrike(st, the_buyDay, endDay, 1, the_headerMessages)
    #1m股票
    for st in ['QQQ', 'SPY', 'IWM']:
        spider_1minute_1stock(st, '2024-11-01', '2024-11-30', the_headerMessages)
    #15m的vix
    the_year = 2024
    the_st = 'VIX'
    spider_15minute_1stock(the_st, the_year, the_headerMessages)

