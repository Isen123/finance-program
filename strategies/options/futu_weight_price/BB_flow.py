import urllib3
from futu import *
from BB_basic_modules import monitor_high, del_highDf, cancel_overHigh_orders, order_module

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def BB_flow(account, trd_ctx, df_monitorHigh, df_buy, endDay, buyDay, endHour, headerMessages, REAL):
    # 高监和撤销过高点模块
    df_monitorHigh, over_high_list = monitor_high(df_monitorHigh, endDay, buyDay, endHour, headerMessages)
    if len(over_high_list) == 0:
        pass
    else:
        cancelID_list, df_monitorHigh, df_buy = del_highDf(df_monitorHigh, df_buy,
                                                           over_high_list, account, trd_ctx, REAL)
        if len(cancelID_list) == 0:
            print('BB本轮无过高点被撤订单=============================')
        else:
            print('BB本轮过高点被撤订单:=============================')
            cancel_overHigh_orders(cancelID_list, account, trd_ctx, REAL)
    # 买入模块
    if df_buy.empty:
        print('BB没有要买入的标的=============================')
    else:
        df_buy = order_module(account, trd_ctx, df_buy, endDay, REAL)
        # pass
    return df_monitorHigh, df_buy


def BB_flow_pro(account, trd_ctx, df_monitorHigh, df_buy, endDay, buyDay, endHour, headerMessages, REAL):
    while True:
        df_monitorHigh, df_buy = BB_flow(account, trd_ctx, df_monitorHigh, df_buy,
                                         endDay, buyDay, endHour, headerMessages, REAL)
        if df_monitorHigh.empty:
            # 将程序文件设为关闭
            open_situation = pd.DataFrame(['close'])
            open_situation.to_csv(
                r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s'
                r'tratege\implement\monitor_open_situation', index=False, encoding='utf-8-sig')
            break
        time.sleep(4)


if __name__ == '__main__':
    # 测试性获取
    test_df_monitorHigh = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
                                      r'u\option_strategies\weightPrice_stratege\implement\test_df_monitorHigh')
    # 测试性获取
    test_df_buy = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
                              r'u\option_strategies\weightPrice_stratege\implement\test_df_buy')

    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    the_REAL = False
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-06-23'
    the_endDay = '2023-06-23'
    the_stock_list = ['QQQ', 'SPY']
    the_gapPrice_list = [1, 1]
    the_level = 0.05
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    # BB_flow(the_account, the_trd_ctx, test_df_monitorHigh, test_df_buy, the_endDay, the_buyDay,
    #         the_endHour, the_headerMessages, the_REAL)
    BB_flow_pro(the_account, the_trd_ctx, test_df_monitorHigh, test_df_buy, the_endDay, the_buyDay,
            the_endHour, the_headerMessages, the_REAL)
    # 关闭链接
    the_trd_ctx.close()
