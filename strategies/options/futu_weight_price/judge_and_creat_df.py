import urllib3
from copy import deepcopy
from basic_tools_FUTU.account_information import get_account_information
from futu import *
from calculate_CP import calculate_all_CP
from get_option_dayKline import tidy_optionDK_to_df

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def judge_and_create_df(stock_list, endDay, buyDay, gapPrice_list,
                        endHour, headerMessages, account, trd_ctx, level, REAL):
    # 测试性获取
    # df_qualified = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Fut'
    #                            r'u\option_strategies\weightPrice_stratege\implement\test_df')
    # 实际性获取
    df_qualified = calculate_all_CP(stock_list, endDay, buyDay, gapPrice_list, endHour, headerMessages)
    # 计算df
    if df_qualified.empty:
        pass
    else:
        df_qualified = tidy_optionDK_to_df(df_qualified, endDay, endHour, headerMessages)
        df_account_information = get_account_information(account, trd_ctx, REAL)
        # print(df_qualified)
        print(df_account_information)
        if REAL:
            # 实盘
            cash = df_account_information.loc[0, 'net_cash_power']
        else:
            # 模拟
            cash = df_account_information.loc[0, 'cash']
        print('现金：', cash)
        # 买入数量计算
        goal_stock_num = df_qualified.shape[0]
        averageCash = cash * level / goal_stock_num
        print('每个标的平均可用资金', averageCash)
        df_qualified['buy_num'] = averageCash / df_qualified['xOpen'] / 100
        for index, row in df_qualified.iterrows():
            df_qualified.loc[index, 'buy_num'] = int(row['buy_num'])
    print('初始df：')
    print(df_qualified)
    # 生成两个衍生df
    df_monitorHigh = deepcopy(df_qualified)
    df_buy = deepcopy(df_qualified)
    try:
        del df_monitorHigh['buy_num']
        del df_buy['close'], df_buy['high']
    except:
        pass
    print('高监df：')
    print(df_monitorHigh)
    print('买入df：')
    print(df_buy)
    return df_monitorHigh, df_buy


if __name__ == '__main__':
    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    the_REAL = False
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-07-03'
    the_endDay = '2023-07-03'
    the_stock_list = ['QQQ', 'SPY']
    the_gapPrice_list = [1, 1]
    the_level = 0.5
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    test_df_monitorHigh, test_df_buy = judge_and_create_df(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list,
                                                           the_endHour, the_headerMessages, the_account, the_trd_ctx,
                                                           the_level, the_REAL)
    # 测试性保存
    test_df_monitorHigh.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s'
                               r'tratege\implement\test_df_monitorHigh', index=False, encoding='utf-8-sig')
    test_df_buy.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s'
                       r'tratege\implement\test_df_buy', index=False, encoding='utf-8-sig')
    # 关闭链接
    the_trd_ctx.close()
