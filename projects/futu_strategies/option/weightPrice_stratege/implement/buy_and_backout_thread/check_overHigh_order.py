import urllib3
from futu import *
from basic_tools_FUTU.account_information import get_orders

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def check_overHigh_order(over_high_list, account, trd_ctx, REAL):
    df_orders = get_orders(account, trd_ctx, REAL)
    # print(df_orders)
    # 将需要撤单的ID整合
    cancelID_list = []
    for index, row in df_orders.iterrows():
        stock_code = row['code'][3:]
        x = 0
        for word in stock_code:
            if word.isdigit():
                break
            x += 1
        stock_name = stock_code[:x]
        if stock_name in over_high_list and row['trd_side'] == 'BUY':
            cancelID_list.append(row['order_id'])
    return cancelID_list


if __name__ == '__main__':
    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    the_REAL = False
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_endHour = 4
    the_buyDay = '2023-05-30'
    the_endDay = '2023-05-30'
    the_stock_list = ['QQQ', 'SPY']
    the_gapPrice_list = [1, 1]
    the_level = 0.2
    check_overHigh_order(['QQQ'], the_account, the_trd_ctx, the_REAL)
    # 关闭链接
    the_trd_ctx.close()
