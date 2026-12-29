from futu import *
import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


# def unlock():
#     trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
#                                   port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
#     ret, new_coin_1h = trd_ctx.unlock_trade('917314')
#     if ret == RET_OK:
#         print('unlock success!')
#     else:
#         print('unlock_trade failed: ', new_coin_1h)
#     trd_ctx.close()


def option_limit_order(account, trd_ctx, stock_objects, end_day,
                       strike_price, action, number, limit_price, longShort, REAL=False):
    """
    期权的限价止盈下单

    实盘：281756460281221119
    股票模拟：4870879
    期权模拟：4870882
    """
    # 判断模拟
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL
    # 判断方向
    if action == 'BUY':
        trd_side = TrdSide.BUY
    else:
        trd_side = TrdSide.SELL
    # 合成code
    code = '{}{}{}{}{}{:.3f}'.format(stock_objects, end_day[2:4], end_day[5:7], end_day[8:10], longShort, strike_price)
    code = code.replace('.', '')
    # 下单
    ret, data = trd_ctx.place_order(acc_id=account, price=limit_price, qty=number, code="US.{}".format(code),
                                    trd_side=trd_side, order_type=OrderType.NORMAL, time_in_force=TimeInForce.DAY,
                                    trd_env=simulate_situation)
    if ret == RET_OK:
        print('{}下单{}成功！'.format(code, action))
        success = True
        # print(new_coin_1h)
        # print(new_coin_1h['order_id'][0])  # 获取下单的订单号
        # print(new_coin_1h['order_id'].values.tolist())  # 转为 list
    else:
        print('{}下单故障: {}'.format(code, data))
        success = False
    return success


def option_code_limit_order(account, trd_ctx, code, action, number, limit_price, REAL=False):
    """
    期权的限价止盈下单

    实盘：281756460281221119
    股票模拟：4870879
    期权模拟：4870882
    """
    # 判断模拟
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL
    # 判断方向
    if action == 'BUY':
        trd_side = TrdSide.BUY
    else:
        trd_side = TrdSide.SELL
    # 下单
    ret, data = trd_ctx.place_order(acc_id=account, price=limit_price, qty=number, code="US.{}".format(code),
                                    trd_side=trd_side, order_type=OrderType.NORMAL, time_in_force=TimeInForce.DAY,
                                    trd_env=simulate_situation)
    if ret == RET_OK:
        print('{}下单{}成功！'.format(code, action))
        success = True
        # print(new_coin_1h)
        # print(new_coin_1h['order_id'][0])  # 获取下单的订单号
        # print(new_coin_1h['order_id'].values.tolist())  # 转为 list
    else:
        print('{}下单故障: {}'.format(code, data))
        success = False
    return success


def cancel_order(account, trd_ctx, ID, REAL):
    # 判断模拟
    if not REAL:
        simulate_situation = TrdEnv.SIMULATE
    else:
        simulate_situation = TrdEnv.REAL
    ret, data = trd_ctx.modify_order(acc_id=account, modify_order_op=ModifyOrderOp.CANCEL,
                                     order_id=ID, trd_env=simulate_situation, qty=0, price=0)
    if ret == RET_OK:
        print('成功撤单{}号订单'.format(ID))
        # print(new_coin_1h)
        # print(new_coin_1h['order_id'][0])  # 获取改单的订单号
        # print(new_coin_1h['order_id'].values.tolist())  # 转为 list
    else:
        print('modify_order error: ', data)


if __name__ == '__main__':
    the_trd_ctx = OpenSecTradeContext(filter_trdmarket=TrdMarket.US, host='127.0.0.1',
                                      port=11111, security_firm=SecurityFirm.FUTUSECURITIES)
    ret, data = the_trd_ctx.unlock_trade('917314')
    the_REAL = True
    if the_REAL:
        the_account = 281756460281221119
    else:
        the_account = 4870882
    the_code = 'SPY230621C437000'
    the_stock_objects = 'SPY'
    the_end_day = '2023-06-21'
    the_longShort = 'C'
    the_strike_price = 437
    the_action = 'SELL'
    the_number = 1
    the_limit_price = 1.01
    the_stop_price = 1.2
    # option_limit_order(the_account, the_trd_ctx, the_stock_objects, the_end_day, the_strike_price,
    #                    the_action, the_number, the_limit_price, the_longShort, the_REAL)
    print(the_account, the_trd_ctx, the_code,
                            the_action, the_number, the_limit_price, the_REAL)
    option_code_limit_order(the_account, the_trd_ctx, the_code,
                            the_action, the_number, the_limit_price, the_REAL)
    # cancel_order(the_account, the_trd_ctx, 4178149464695149584, REAL=False)
    the_trd_ctx.close()
