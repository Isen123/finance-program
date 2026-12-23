if short_coin == 'USDT' and long_coin == 'USD':
    # '''计算兑换币数与合约张数 '''
    # # usdt合约保证金=usdt合约每手价格*手数/杠杆
    # shrink_usdt_cost = (short_sell_price * usdt_percost) * number / lever
    # # usd合约数=usdt合约保证金*杠杆/usd合约每手价格
    # shrink_usd_number = round(shrink_usdt_cost * lever / usd_percost)
    # shrink_usd_coin = shrink_usd_number * usd_percost * 2.08 / lever
    # '''兑换币'''
    # order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash',
    #                                   side='buy', ccy='USDT', ordType='market', sz=shrink_usd_coin)
    # # 收缩，买入short_instId，卖出long_instId
    # order = tradeAPI.place_multiple_orders([
    #     {'instId': short_instId, 'tdMode': 'cross', 'side': 'buy',
    #      'ordType': 'market', 'sz': str(number)},
    #     {'instId': long_instId, 'tdMode': 'cross', 'side': 'sell',
    #      'ordType': 'market', 'sz': str(shrink_usd_number)}])
    # pos = read_position(id_pair)
    # write_position(id_pair, pos, [number, -shrink_usd_number])
    # print('\nUSDT-USD shrink result *****************************')
    # print(order)
    # print(order_coin)
    # print('-------------------', '\n-------------------')
    pass
elif short_coin == 'USD' and long_coin == 'USDT':
    # '''计算兑换币数与合约张数 '''
    # # usdt合约保证金=usdt合约每手价格*手数/杠杆
    # shrink_usdt_cost = (long_buy_price * usdt_percost) * number / lever
    # # usd合约数=usdt合约保证金*杠杆/usd合约每手价格
    # shrink_usd_number = round(shrink_usdt_cost * lever / usd_percost)
    # shrink_usd_coin = shrink_usd_number * usd_percost * 2.08 / lever
    # '''兑换币'''
    # order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash',
    #                                   side='buy', ccy='USDT', ordType='market', sz=shrink_usd_coin)
    # # 收缩，买入short_instId，卖出long_instId
    # order = tradeAPI.place_multiple_orders([
    #     {'instId': short_instId, 'tdMode': 'cross', 'side': 'buy',
    #      'ordType': 'market', 'sz': str(shrink_usd_number)},
    #     {'instId': long_instId, 'tdMode': 'cross', 'side': 'sell',
    #      'ordType': 'market', 'sz': str(number)}])
    # pos = read_position(id_pair)
    # write_position(id_pair, pos, [shrink_usd_number, -number])
    # print('\nUSD-USDT shrink result *****************************')
    # print(order)
    # print(order_coin)
    # print('-------------------', '\n-------------------')
    pass





    if short_coin == 'USDT' and long_coin == 'USD':
        # '''计算兑换币数与合约张数'''
        # # usdt合约保证金=usdt合约每手价格*手数/杠杆
        # expand_usdt_cost = (short_buy_price * usdt_percost) * number / lever
        # # usd合约数=usdt合约保证金*杠杆/usd合约每手价格
        # expand_usd_number = round(expand_usdt_cost * lever / usd_percost)
        # # 买入币数=usd合约数*合约价值*保险系数/杠杆
        # expand_usd_coin = expand_usd_number * usd_percost * 2.08 / lever
        # order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash', side='buy', ccy='USDT',
        #                                   ordType='market',
        #                                   sz=expand_usd_coin)
        # # 扩张，买入long_instId，卖出short_instId
        # order = tradeAPI.place_multiple_orders([
        #     {'instId': long_instId, 'tdMode': 'cross', 'side': 'buy',
        #      'ordType': 'market', 'sz': str(expand_usd_number)},
        #     {'instId': short_instId, 'tdMode': 'cross', 'side': 'sell',
        #      'ordType': 'market', 'sz': str(number)}])
        # pos = read_position(id_pair)
        # write_position(id_pair, pos, [-number, expand_usd_number])
        # print('\nUSDT-USD expand result *****************************')
        # print(order)
        # print(order_coin)
        # print('-------------------', '\n-------------------')
        pass
    elif short_coin == 'USD' and long_coin == 'USDT':
        # '''计算兑换币数与合约张数'''
        # # usdt合约保证金=usdt合约每手价格*手数/杠杆
        # expand_usdt_cost = (long_sell_price * usdt_percost) * number / lever
        # # usd合约数=usdt合约保证金*杠杆/usd合约每手价格
        # expand_usd_number = round(expand_usdt_cost * lever / usd_percost)
        # expand_usd_coin = expand_usd_number * usd_percost * 2.08 / lever
        # order_coin = tradeAPI.place_order(instId='{}-USDT'.format(coin_name), tdMode='cash', side='buy', ccy='USDT',
        #                                   ordType='market', sz=expand_usd_coin)
        # # 扩张，买入long_instId，卖出short_instId
        # order = tradeAPI.place_multiple_orders([
        #     {'instId': long_instId, 'tdMode': 'cross', 'side': 'buy',
        #      'ordType': 'market', 'sz': str(number)},
        #     {'instId': short_instId, 'tdMode': 'cross', 'side': 'sell',
        #      'ordType': 'market', 'sz': str(expand_usd_number)}
        # ])
        # pos = read_position(id_pair)
        # write_position(id_pair, pos, [-expand_usd_number, number])
        # print('\nUSD-USDT expand result *****************************')
        # print(order)
        # print(order_coin)
        # print('-------------------', '\n-------------------')
        pass