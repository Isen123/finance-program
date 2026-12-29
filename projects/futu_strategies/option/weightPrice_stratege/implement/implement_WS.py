from futu import *
from CP_judge_thread.judge_and_creat_df import judge_and_create_df
from buy_and_backout_thread.BB_flow import BB_flow_pro
from sell_thread.sell_thread import sell_flow
import pandas as pd
import threading

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

'''
实盘需检查区域：
calculate_CP.py高收值、CP过滤值确定
judge_and_creat_df.py更改为实际性获取
BB_basic_modules.py——order_module买入数值设定,确认买卖段的代码打开
implement_WS.py——auto_flow买入时间更正、主要参数设置
'''


def flow(account, stock_list, endDay, buyDay, gapPrice_list, level, endHour, headerMessages, REAL):
    # 将程序文件设为开启
    open_situation = pd.DataFrame(['open'])
    open_situation.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s'
                          r'tratege\implement\monitor_open_situation', index=False, encoding='utf-8-sig')
    # CP_judge_thread模块
    print('CP_judge_thread模块==============================================================================')
    df_monitorHigh, df_buy = judge_and_create_df(stock_list, endDay, buyDay, gapPrice_list,
                                                 endHour, headerMessages, account, trd_ctx, level, REAL)
    print('CP_judge_thread模块结束==============================================================================')
    if df_monitorHigh.empty:
        print('今日无合格标的，运行结束！')
    else:
        print('今日有合格标的，进入买撤、卖单双线程！！！')
        threads = []
        # buy_and_backout_thread线程
        threads.append(threading.Thread(target=BB_flow_pro, args=(account, trd_ctx, df_monitorHigh, df_buy, endDay,
                                                                  buyDay, endHour, headerMessages, REAL)))
        # sell_thread线程
        threads.append(threading.Thread(target=sell_flow, args=(account, trd_ctx, df_buy, REAL)))

        # 开始全部线程
        for thread in threads:
            thread.start()
        # 等多线程全部结束
        for thread in threads:
            thread.join()
    end = True
    return end


def auto_flow(account, stock_list, endDay, buyDay, gapPrice_list, level, endHour, headerMessages, REAL):
    buy_year = int(str(buyDay).split()[0].split('-')[0])
    buy_month = int(str(buyDay).split()[0].split('-')[1])
    buy_day = int(str(buyDay).split()[0].split('-')[2])
    # 实盘时间
    tOpen = pd.datetime(buy_year, buy_month, buy_day, endHour + 17, 31)
    tChange = pd.datetime(buy_year, buy_month, buy_day, endHour + 17, 32)
    while True:
        t = pd.datetime.now()
        print(str(t)[:19])
        time.sleep(0.1)
        # if tOpen <= t <= tChange:
        if tOpen <= t:
            end = flow(account, stock_list, endDay, buyDay, gapPrice_list,
                       level, endHour, headerMessages, REAL)
            if end:
                break


if __name__ == '__main__':
    trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                  port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    ret, data = trd_ctx.unlock_trade('917314')
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    the_REAL = False
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-07-17'
    the_endDay = '2023-07-17'
    the_level = 0.005
    the_stock_list = ['SPY', 'QQQ']
    the_gapPrice_list = [1, 1]
    # the_oneBuyNum_list = [1000, 100]
    # flow(the_account, the_stock_list, the_endDay, the_buyDay,
    #      the_gapPrice_list, the_level, the_endHour, the_headerMessages, the_REAL)
    auto_flow(the_account, the_stock_list, the_endDay, the_buyDay,
              the_gapPrice_list, the_level, the_endHour, the_headerMessages, the_REAL)
    # 关闭链接
    trd_ctx.close()
