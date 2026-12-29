from execution_module import buying_decision, selling_monitor
import pandas as pd
import datetime
import time

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def implement(stock_list, endDay, buyDay, gapPrice_list, level, endHour, account_number,
              buy_limitRate, qualified_goalRate, headerMessages):
    buy_year = int(str(buyDay).split()[0].split('-')[0])
    buy_month = int(str(buyDay).split()[0].split('-')[1])
    buy_day = int(str(buyDay).split()[0].split('-')[2])
    # 实盘时间
    tOpen = pd.datetime(buy_year, buy_month, buy_day, endHour + 17, 30)
    tChange = pd.datetime(buy_year, buy_month, buy_day, endHour + 17, 31)
    tClose = tOpen + datetime.timedelta(hours=6.5)
    # 测试时间
    # testT = 44
    # tOpen =   pd.datetime(2023, 2, 28, 0, testT)
    # tChange = pd.datetime(2023, 2, 28, 0, testT + 1)
    # tClose =  pd.datetime(2023, 2, 28, 0, testT + 2)
    # 开盘与等待逻辑
    while True:
        t = pd.datetime.now()
        print(str(t)[:19])
        if tOpen <= t <= tChange:
            time.sleep(2)
            buying_decision(stock_list, endDay, buyDay, gapPrice_list, level, endHour, account_number,
                            buy_limitRate, qualified_goalRate, headerMessages)
            break
        elif t < tOpen or t >= tClose:
            print('等待开盘......')
            time.sleep(0.2)
        else:
            break
    # 监听逻辑
    while True:
        t = pd.datetime.now()
        print('\n', t)
        if tOpen < t < tClose:
            stop_monitor = selling_monitor(account_number, stock_list, gapPrice_list, endDay,
                                           buyDay, endHour, qualified_goalRate, headerMessages)
            if stop_monitor == 'y':
                print('无需监听股票!')
                break


if __name__ == '__main__':
    # the_stock_open_list = [410.35, 304.9, 211.755]  # 临时使用
    # test_q = Queue()
    the_account_number = 20200114180859493
    the_endHour = 5
    the_buyDay = '2023-02-27'
    the_endDay = '2023-03-03'
    the_level = 0.7
    the_buy_limitRate = 1.2
    the_qualified_goalRate = 1.5
    # the_stock_list = ['SPY', 'QQQ', 'AMZN', 'GOOGL', 'NVDA', 'MSFT', 'TSLA', 'META']
    # the_gapPrice_list = [1, 1, 1, 1, 2.5, 2.5, 2.5, 2.5]
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['Stock/8.1.01 (iPhone; iOS 16.2; Scale/3.00) tigerbrokers',
                          'Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUifQ.eyJub25jZSI6IlUzUXdHazdTNmZKUkJpTGtzcEdic3hudUV1Yml6dSIsImlzcyI6IkdMT0JBTCJ9.VFD-DNpWBliHGzpklhanx8ZXSBXcjX6Hzv5VgJ1ZzgebXbcd4uiHM38szKrA0aciSB_DVuFWVt6fW0OZu_fcig'
                          ]
    implement(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_level, the_endHour, the_account_number,
              the_buy_limitRate, the_qualified_goalRate, the_headerMessages)
