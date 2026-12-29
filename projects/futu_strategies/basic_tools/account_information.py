import time

from futu import *

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def get_account_information(account, trd_ctx, REAL):
    # 开启连接
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL

    # 获取账户ID
    # ret, new_coin_1h = trd_ctx.get_acc_list()
    # if ret == RET_OK:
    #     print(new_coin_1h)
    #     # print(new_coin_1h['acc_id'][0])  # 取第一个账号
    #     # print(new_coin_1h['acc_id'].values.tolist())  # 转为 list
    # else:
    #     print('get_acc_list error: ', new_coin_1h)

    # 获取账户资金
    ret, data = trd_ctx.accinfo_query(acc_id=account,
                                      trd_env=simulate_situation,
                                      refresh_cache=True
                                      )
    if ret == RET_OK:
        # print(new_coin_1h)
        # print(new_coin_1h['power'][0])  # 取第一行的购买力
        # print(new_coin_1h['power'].values.tolist())  # 转为 list
        print('')
    else:
        print('accinfo_query error: ', data)

    return data


def get_orders(account, trd_ctx, REAL):
    # 开启连接
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL
    ret, data = trd_ctx.order_list_query(acc_id=account,
                                         trd_env=simulate_situation,
                                         refresh_cache=True
                                         )
    if ret == RET_OK:
        pass
        # print(new_coin_1h)
    else:
        print('order_list_query error: ', data)
    for index, row in data.iterrows():
        if row['order_status'] == 'FILLED_ALL' or row['order_status'] == 'CANCELLED_ALL':
            data = data.drop(labels=index)
    return data


def get_position(account, trd_ctx, REAL):
    # 开启连接
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL
    ret, data = trd_ctx.position_list_query(
        acc_id=account,
        trd_env=simulate_situation,
        refresh_cache=True
    )
    if ret == RET_OK:
        # print(new_coin_1h)
        pass
    else:
        print('position_list_query error: ', data)
    return data


if __name__ == '__main__':
    """
    实盘：281756460281221119
    股票模拟：4870879
    期权模拟：4870882
    """
    the_REAL = True
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    # 打开链接
    trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                  port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    account_information = get_account_information(the_account, trd_ctx, the_REAL)
    print(account_information)
    df_orders = get_orders(the_account, trd_ctx, the_REAL)
    print(df_orders)
    # new_coin_1h=get_position(the_account, trd_ctx, the_REAL)
    # print(new_coin_1h)
    # 关闭链接
    trd_ctx.close()
