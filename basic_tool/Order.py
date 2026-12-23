import okex.Account_api as Account
import okex.Trade_api as Trade

simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                    "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']


def limit_order(*message, instId, side, posSide, price, number, lever, ordType='limit'):
    """
    instId = 'BTC-USDT-SWAP' 交易对象
    side = 'buy' / 'sell' 开仓或平仓
    posSide = 'long' / 'short' 做多做空
    """
    # 调整杠杆
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    accountAPI.set_leverage(instId=instId, lever=lever, mgnMode='cross')
    # 下单
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False)
    '''
    2.sz：
    当币币/币币杠杆以限价买入和卖出时，指交易货币数量。
    当币币/币币杠杆以市价买入时，指计价货币的数量。
    当币币/币币杠杆以市价卖出时，指交易货币的数量。
    当交割、永续、期权买入和卖出时，指合约张数。
    2.side决定开仓平仓，posSide决定做多做空，空仓时只能开仓（side='buy'）
    '''
    order = tradeAPI.place_order(instId=instId, ccy='USDT', tdMode='cross', side=side, posSide=posSide,
                                 ordType=ordType, px=price, sz=number)
    print(order)


def market_order(*message, instId, side, posSide, number, lever, ccy='USDT', ordType='market'):
    """
    instId = 'BTC-USDT-SWAP' 交易对象
    side = 'buy' / 'sell' 开仓或平仓
    posSide = 'long' / 'short' 做多做空
    """
    # 调整杠杆
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI.set_leverage(instId=instId, lever=lever, mgnMode='cross')
    # 下单
    tradeAPI = Trade.TradeAPI(api_key, secret_key, passphrase, False)
    '''
    2.sz：
    当币币/币币杠杆以限价买入和卖出时，指交易货币数量。
    当币币/币币杠杆以市价买入时，指计价货币的数量。
    当币币/币币杠杆以市价卖出时，指交易货币的数量。
    当交割、永续、期权买入和卖出时，指合约张数。
    2.side决定开仓平仓，posSide决定做多做空，空仓时只能开仓（side='buy'）
    '''
    order = tradeAPI.place_order(instId=instId, tdMode='cross', side=side, posSide=posSide,
                                 ordType=ordType, sz=number)
    print(order)


market_order(simulate_message,
             instId='BTC-USDT',
             side='buy',
             number=10,
             lever=100)
