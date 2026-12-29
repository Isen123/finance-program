import os
import okex.Trade_api as Trade
import okex.Market_api as Market
import okex.Account_api as Account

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


def get_coin_price(coinItem):
    # 数据获取
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    '''调用函数'''
    marketAPI = Market.MarketAPI(api_key, secret_key, passphrase, False, flag)
    coinCt = coinItem[0]
    result1 = marketAPI.get_ticker(coinCt)
    tikers1 = result1['new_coin_1h'][0]
    coin_sellPrice = dict(tikers1)['askPx']
    return float(coin_sellPrice)


def shrink_in(message, coinItem, swapCt_faceValue):
    """开仓函数"""
    '''解码'''
    # 解码币参数
    coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
    # 解码信息参数
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用函数'''
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    '''计算下单量并下单'''
    coinPrice = get_coin_price(coinItem)
    coin_onceOpenNumber = onceOpenNumber * swapCt_faceValue * coinPrice * 1.00069
    order = tradeAPI.place_multiple_orders([
        {'instId': coinCt, 'tdMode': 'cross', 'side': 'buy', 'ccy': 'USDT',
         'ordType': 'market', 'sz': str(coin_onceOpenNumber)},
        {'instId': swapCt, 'tdMode': 'cross', 'side': 'sell',
         'ordType': 'market', 'sz': str(onceOpenNumber)}])
    print(order)
    order_result = order['code']
    print('下单返回参数：{}'.format(order_result))
    if order_result == '0':
        print('{}下单成功！\n'.format(coinCt.split('-', 1)[0]))
    else:
        print('{}下单故障！！！！！！！！！\n'.format(coinCt.split('-', 1)[0]))



def out(message, coinItem, swapCt_faceValue):
    """平仓函数"""
    '''解码'''
    # 解码币参数
    coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
    # 解码信息参数
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用函数'''
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False, flag)
    # 查看持仓信息  Get Positions
    coin_pos = float(accountAPI.get_positions(instId=coinCt)['new_coin_1h'][0]['pos'])
    swap_pos = float(accountAPI.get_positions(instId=swapCt)['new_coin_1h'][0]['pos'])
    '''计算下单量并下单'''
    closeTime = -swap_pos / onceOpenNumber
    coin_onceOpenNumber = coin_pos / closeTime
    order = tradeAPI.place_multiple_orders([
        {'instId': coinCt, 'tdMode': 'cross', 'side': 'sell', 'ccy': 'USDT',
         'ordType': 'market', 'sz': str(coin_onceOpenNumber)},
        {'instId': swapCt, 'tdMode': 'cross', 'side': 'buy',
         'ordType': 'market', 'sz': str(onceOpenNumber)}])
    print(order)
    order_result = order['code']
    print('下单返回参数：{}'.format(order_result))
    if order_result == '0':
        print('{}下单成功！\n'.format(coinCt.split('-', 1)[0]))
    else:
        print('{}下单故障！！！！！！！！！\n'.format(coinCt.split('-', 1)[0]))


if __name__ == '__main__':
    simulate_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '2']
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    coinItem = ['BTC-USDT', 5]
    swapCt_faceValue = 0.01
    shrink_in(simulate_message, coinItem, swapCt_faceValue)
    # out(simulate_message, coinItem, swapCt_faceValue)
