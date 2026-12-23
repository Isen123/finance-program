import okex.Account_api as Account
import okex.Trade_api as Trade
import pandas as pd

"""
instId = 'BTC-USDT-SWAP' 交易对象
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


def adjust_lever(message, id_pair, lever):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    short_instId, long_instId = id_pair[0], id_pair[1]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI.set_leverage(instId=short_instId, lever=lever, mgnMode='cross')
    accountAPI.set_leverage(instId=long_instId, lever=lever, mgnMode='cross')


def read_position(id_pair):
    try:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\OKEx_API\Hedg'
                         r'e_Arbitrage\situation\{}=={}'.format(id_pair[0], id_pair[1]))
    except:
        df = 'no'
    if str(df) != 'no':
        short_position = df.iloc[0]['short_position']
        long_position = df.iloc[0]['long_position']
    else:
        short_position = 0
        long_position = 0
    return [short_position, long_position]


def write_position(id_pair, position, delta):
    short_delta, long_delta = delta[0], delta[1]
    short_position, long_position = position[0], position[1]
    short_instId, long_instId = id_pair[0], id_pair[1]
    situation = pd.DataFrame(
        {'objects': '{}=={}'.format(short_instId, long_instId), 'short_position': short_position + short_delta,
         'long_position': long_position + long_delta},
        pd.Index(range(1)))
    situation.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\OKE'
                     r'x_API\Hedge_Arbitrage\situation\{}=={}'.format(short_instId, long_instId),
                     index=False)


def sell_usd(message, coin):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    btc_result = accountAPI.get_account(coin)
    btc_result = btc_result['new_coin_1h'][0]['details'][0]
    btc_result = float(btc_result['availEq']) - 0.000001
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    order = tradeAPI.place_order(instId='{}-USDT'.format(coin), tdMode='cash', side='sell', ccy='USDT',
                                 ordType='market', sz=btc_result)
    return order


def shrink_in(message, id_pair):
    """收缩"""
    global order_coin
    '''传入，获取参数'''
    # usd_mul参考 usdt合约价值/usd合约价值
    short_instId, long_instId, usdt_percost, usd_percost, usd_mul, number, lever \
        = id_pair[0], id_pair[1], id_pair[9], id_pair[10], id_pair[8], id_pair[7], id_pair[6]
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用下单函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    '''调整杠杆'''
    adjust_lever(message, id_pair, lever)
    '''判断short与long的币种'''
    short_coin = short_instId.split('-', maxsplit=2)[1]
    long_coin = long_instId.split('-', maxsplit=2)[1]
    coin_name = long_instId.split('-', maxsplit=2)[0]
    if short_coin == long_coin:
        if short_coin == "USD":
            '''计算兑换币数与合约张数 '''
            number = number * usd_mul
            shrink_usd_coin = number * usd_percost * 1.08 * 2 / lever
            '''兑换币'''
            order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash',
                                              side='buy', ccy='USDT', ordType='market', sz=shrink_usd_coin)
        else:
            order_coin = '0'
        order = tradeAPI.place_multiple_orders([
            {'instId': short_instId, 'tdMode': 'cross', 'side': 'buy',
             'ordType': 'market', 'sz': str(number)},
            {'instId': long_instId, 'tdMode': 'cross', 'side': 'sell',
             'ordType': 'market', 'sz': str(number)}])
        pos = read_position(id_pair)
        write_position(id_pair, pos, [number, -number])
        print('\n##############################')
        print('SAME-COIN shrink result:')
        print(order)
        if str(order_coin) != '0':
            print(order_coin)
        print('##############################\n')


def expand_in(message, id_pair):
    """扩张"""
    global order, order_coin
    '''传入，获取参数'''
    short_instId, long_instId, usdt_percost, usd_percost, usd_mul, number, lever \
        = id_pair[0], id_pair[1], id_pair[9], id_pair[10], id_pair[8], id_pair[7], id_pair[6]
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用下单函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    '''判断short与long的币种'''
    short_coin = short_instId.split('-', maxsplit=2)[1]
    long_coin = long_instId.split('-', maxsplit=2)[1]
    coin_name = long_instId.split('-', maxsplit=2)[0]
    if short_coin == long_coin:
        if short_coin == "USD":
            '''计算兑换币数与合约张数 '''
            number = number * usd_mul
            shrink_usd_coin = number * usd_percost * 1.08 * 2 / lever
            '''兑换币'''
            order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash',
                                              side='buy', ccy='USDT', ordType='market', sz=shrink_usd_coin)
        else:
            order_coin = '0'
        order = tradeAPI.place_multiple_orders([
            {'instId': short_instId, 'tdMode': 'cross', 'side': 'sell',
             'ordType': 'market', 'sz': str(number)},
            {'instId': long_instId, 'tdMode': 'cross', 'side': 'buy',
             'ordType': 'market', 'sz': str(number)}])
        pos = read_position(id_pair)
        write_position(id_pair, pos, [-number, number])
        print('\n##############################')
        print('SAME-COIN shrink result:')
        print(order)
        if str(order_coin) != '0':
            print(order_coin)
        print('##############################\n')


def out(message, id_pair):
    """卖出"""
    global order, usd_number
    '''传入，获取参数'''
    short_instId, long_instId, usd_mul, number = id_pair[0], id_pair[1], id_pair[8], id_pair[7]
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    position = read_position(id_pair)
    short_position, long_position = position[0], position[1]
    '''判断short与long的币种'''
    short_coin = short_instId.split('-', maxsplit=2)[1]
    long_coin = long_instId.split('-', maxsplit=2)[1]
    coin_name = long_instId.split('-', maxsplit=2)[0]
    '''导入下单函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    if short_coin == long_coin:
        if short_coin == 'USD':
            number = number * usd_mul
        if short_position < 0:
            order = tradeAPI.place_multiple_orders([
                {'instId': short_instId, 'tdMode': 'cross', 'side': 'buy',
                 'ordType': 'market', 'sz': str(number)},
                {'instId': long_instId, 'tdMode': 'cross', 'side': 'sell',
                 'ordType': 'market', 'sz': str(number)}])
            pos = read_position(id_pair)
            write_position(id_pair, pos, [number, -number])
            print('\n##############################')
            print('SAME-COIN out expand order result:')
            print(order)
            print('##############################\n')
        if short_position > 0:
            order = tradeAPI.place_multiple_orders([
                {'instId': short_instId, 'tdMode': 'cross', 'side': 'sell',
                 'ordType': 'market', 'sz': str(number)},
                {'instId': long_instId, 'tdMode': 'cross', 'side': 'buy',
                 'ordType': 'market', 'sz': str(number)}])
            pos = read_position(id_pair)
            write_position(id_pair, pos, [-number, number])
            print('\n##############################')
            print('SAME-COIN out shink order result')
            print(order)
            print('##############################\n')
        if short_coin == 'USD':
            sell_usd(message, coin_name)

if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    # 短期标的，长期标的，shrink进场率，expand进场率，shrink出场率，expand出场率，杠杆，usdt买入张数，usd倍率，usdt合约价值，币本位合约价值
    instid_pair = ['ETH-USDT-SWAP', 'ETH-USDT-210416', 0.01, -0.01, 0, 0, 70, 10, 20, 0.1, 10]
    # instid_pair = ['BTC-USDT', 'BTC-USDT-SWAP', 0.01, -0.01, 0, 0, 10, 10, 20, 0.2, 10]
    first_lever_list = [100, 66, 50, 40, 33]
    second_lever_list = [75, 50, 40, 33]
    # shrink_in(simulate_message, instid_pair)
    out(simulate_message, instid_pair)
