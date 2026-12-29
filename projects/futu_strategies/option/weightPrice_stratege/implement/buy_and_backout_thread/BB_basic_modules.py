import urllib3
from futu import *
from basic_tools_FUTU.order_option import cancel_order, option_limit_order
from check_overHigh_order import check_overHigh_order
from get_option_dayKline import tidy_optionDK_to_df

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def monitor_high(df_monitorHigh, endDay, buyDay, endHour, headerMessages):
    """本模块负责多线程测算高监df中p2的high"""
    # print('更新前高监df：')
    # print(df_monitorHigh)
    del df_monitorHigh['close'], df_monitorHigh['high']
    df_monitorHigh = tidy_optionDK_to_df(df_monitorHigh, endDay, endHour, headerMessages)
    df_monitorHigh['highRate'] = (df_monitorHigh['high'] / df_monitorHigh['xOpen']) - 1
    print('BB本轮最新高监df=============================')
    print(df_monitorHigh)
    over_high_list = []
    for index, row in df_monitorHigh.iterrows():
        if row['highRate'] >= row['goalRate']:
            over_high_list.append(row['name'])
    # print('本轮过高点被排除的股票=============================')
    # print(over_high_list)
    return df_monitorHigh, over_high_list


def del_highDf(df_monitorHigh, df_buy, over_high_list, account, trd_ctx, REAL):
    for over_high_stock in over_high_list:
        df_monitorHigh = df_monitorHigh[~df_monitorHigh.isin([over_high_stock])].dropna(axis=0)
        df_buy = df_buy[~df_buy.isin([over_high_stock])].dropna(axis=0)
    print('BB删除过高点股票后的高监df=============================')
    print(df_monitorHigh)
    print('BB删除过高点股票后的买入df=============================')
    print(df_buy)
    # 检查并撤销过高点的买单
    cancelID_list = check_overHigh_order(over_high_list, account, trd_ctx, REAL)
    return cancelID_list, df_monitorHigh, df_buy


def cancel_overHigh_orders(cancelID_list, account, trd_ctx, REAL):
    threads = []
    for ID in cancelID_list:
        threads.append(threading.Thread(target=cancel_order, args=(account, trd_ctx, ID, REAL)))
    # 开始全部线程
    for thread in threads:
        thread.start()
    # 等多线程全部结束
    for thread in threads:
        thread.join()


def order_module(account, trd_ctx, df_buy, endDay, REAL):
    # 买入数值设定
    one_buy_num = 10
    increase_tolerance = 1.1
    # 买入流程
    print('BB下单前买入df=============================')
    print(df_buy)
    threads = []
    for index, row in df_buy.iterrows():
        # 确定做多做空
        if row['signal'] == 'call':
            strike_price = row['Strike_c2']
            longShort = 'C'
        else:
            strike_price = row['Strike_p2']
            longShort = 'P'
        # 确定买入数量
        if row['buy_num'] <= one_buy_num:
            now_buy_num = row['buy_num']
        else:
            now_buy_num = one_buy_num
        df_buy.loc[index, 'buy_num'] = row['buy_num'] - now_buy_num
        buyPrice = '%.2f' % (row['xOpen'] * increase_tolerance)
        buyPrice = float(str(buyPrice).split('.')[0] + '.' + str(buyPrice).split('.')[1][:2]) + 0.01
        success = option_limit_order(account, trd_ctx, row['name'], endDay, strike_price, "BUY", now_buy_num,
                                     buyPrice, longShort, REAL)
        if success:
            pass
        else:
            # 若下单失败，则让买入量不变
            df_buy.loc[index, 'buy_num'] = row['buy_num']
    df_buy = df_buy[df_buy.loc[:] != 0].dropna()
    print('BB下单后买入df=============================')
    print(df_buy)
    return df_buy


if __name__ == '__main__':
    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    ret, data = the_trd_ctx.unlock_trade('917314')
    the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-05-30'
    the_endDay = '2023-05-30'
    the_stock_list = ['QQQ', 'SPY']
    the_gapPrice_list = [1, 1]
    the_level = 0.2
    the_REAL = False
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    # 测试性获取
    test_df_monitorHigh = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
                                      r'u\option_strategies\weightPrice_stratege\implement\test_df_monitorHigh')
    # 测试性获取
    test_df_buy = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
                              r'u\option_strategies\weightPrice_stratege\implement\test_df_buy')
    # monitor_high(test_df_monitorHigh, the_endDay, the_buyDay, the_endHour, the_headerMessages)
    # order_module(the_account, the_trd_ctx, test_df_buy, the_endDay, the_REAL)
    # 关闭链接
    the_trd_ctx.close()
