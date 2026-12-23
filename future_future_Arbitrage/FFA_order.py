import okex.Trade_api as Trade

"""
side = 'buy' / 'sell' 开仓或平仓
posSide = 'long' / 'short' 做多做空
注意：
2.sz：
当币币/币币杠杆以限价买入和卖出时，指交易货币数量。
当币币/币币杠杆以市价买入时，指计价货币的数量。
当币币/币币杠杆以市价卖出时，指交易货币的数量。
当交割、永续、期权买入和卖出时，指合约张数。
2.side决定开仓平仓，posSide决定做多做空
buy-long:买入开多
sell-short:卖出开空
buy-short:买入平多
sell-long:卖出平空
"""


def shrink(message, id_pair, short_id, long_id):
    """收缩"""
    '''传入，获取参数'''
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    instid, once_num, expand_judge_rate, shrink_judge_rate = id_pair[0], id_pair[1], id_pair[2], id_pair[3]
    '''调用下单函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    '''下单'''
    order = tradeAPI.place_multiple_orders([
        {'instId': short_id, 'tdMode': 'cross', 'side': 'buy',
         'ordType': 'market', 'sz': str(once_num)},
        {'instId': long_id, 'tdMode': 'cross', 'side': 'sell',
         'ordType': 'market', 'sz': str(once_num)}])
    order_situation = order['code']
    if order_situation == '0':
        print('下单成功！')
    else:
        print('下单故障！')
        print(order)


def expand(message, id_pair, short_id, long_id):
    """扩张"""
    global order, order_coin
    '''传入，获取参数'''
    instid, once_num, expand_judge_rate, shrink_judge_rate = id_pair[0], id_pair[1], id_pair[2], id_pair[3]
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用下单函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    '''下单'''
    order = tradeAPI.place_multiple_orders([
        {'instId': short_id, 'tdMode': 'cross', 'side': 'sell',
         'ordType': 'market', 'sz': str(once_num)},
        {'instId': long_id, 'tdMode': 'cross', 'side': 'buy',
         'ordType': 'market', 'sz': str(once_num)}])
    order_situation = order['code']
    if order_situation == '0':
        print('下单成功！')
    else:
        print('下单故障！')
        print(order)


if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    instid_pair = ['ETH-USDT', 20, 0, 0.005]
    expand(simulate_message, instid_pair, 'BTC-USDT-210618', 'BTC-USDT-210625')
