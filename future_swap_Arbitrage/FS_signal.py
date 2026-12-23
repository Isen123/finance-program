import okex.Market_api as Market
import pandas as pd
from Hedge_Arbitrage.profits_calculate import profits_calculate
import okex.Account_api as Account
from Hedge_Arbitrage.lever_data.Max_lever_calculate import max_result

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def premium_rate(id_pair):
    global signal
    # 数据获取
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    short_instid, long_instid = id_pair[0], id_pair[1]
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    marketAPI = Market.MarketAPI(api_key, secret_key, passphrase, False, flag)
    result1 = marketAPI.get_ticker(short_instid)
    result2 = marketAPI.get_ticker(long_instid)
    tikers1 = result1['new_coin_1h'][0]
    tikers2 = result2['new_coin_1h'][0]
    short_tiker = dict(tikers1)
    long_tiker = dict(tikers2)

    # 计算long与short的tiker与最近成交价
    long_sell = float(long_tiker['askPx']), float(long_tiker['askSz'])
    long_last = float(long_tiker['last'])
    long_buy = float(long_tiker['bidPx']), float(long_tiker['bidSz'])
    short_sell = float(short_tiker['askPx']), float(short_tiker['askSz'])
    short_last = float(short_tiker['last'])
    short_buy = float(short_tiker['bidPx']), float(short_tiker['bidSz'])
    # 打印报价
    # print('long_sell:', long_sell)
    # print('long_last: ', long_last)
    # print('long_buy: ', long_buy)
    # print('------------')
    # print('short_sell:', short_sell)
    # print('short_last:', short_last)
    # print('short_buy:', short_buy)
    # print('-------------------')
    # 计算溢价率
    shrink_premium_rate = (long_sell[0] - short_buy[0]) / short_buy[0]  # 做多long，做空short
    expand_premium_rate = (long_buy[0] - short_sell[0]) / short_sell[0]  # 做空long，做多short
    return shrink_premium_rate, expand_premium_rate, long_sell[0], short_buy[0], long_buy[0], short_sell[0]


def get_position(instid_pair):
    global position
    try:
        df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\OKEx_API\Hedg'
                         r'e_Arbitrage\situation\{}=={}'.format(instid_pair[0], instid_pair[1]))
    except:
        df = 'no'
    if str(df) != 'no':
        position = df.iloc[0]['long_position']
    else:
        position = 0
    return position


def adjust_lever_basic(message, id_pair, lever):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    short_instId, long_instId = id_pair[0], id_pair[1]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI.set_leverage(instId=short_instId, lever=lever, mgnMode='cross')
    accountAPI.set_leverage(instId=long_instId, lever=lever, mgnMode='cross')


def get_availEq(message, id_pair, lever_list):
    lever_grade = 0
    adjust_lever_basic(message, id_pair, lever_list[lever_grade])
    max_number = get_max_num(message, id_pair)
    short_max, long_max = max_number[0], max_number[1]
    print('\n#############################')
    print('杠杆水平: {}, 最大开仓量:{}'.format(lever_list[lever_grade], max_number))
    print('#############################\n')


def get_max_num(message, id_pair):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    short_id_pair, long_id_pair = id_pair[0], id_pair[1]
    short_max_open = accountAPI.get_maximum_trade_size(short_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
    long_max_open = accountAPI.get_maximum_trade_size(long_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
    return [short_max_open['maxBuy'], long_max_open['maxBuy']]


def in_signal(message, id_pair, lever_list):
    """
    long过低时开扩张仓，进行收缩操作
    long过高时开收缩仓，进行收缩操作
    """
    global signal, max_results
    # 传入参数
    short_instid, long_instid, shrink_in_rate, expand_in_rate, shrink_out_rate, expand_out_rate, number, usdt_percost, usd_percost \
        = id_pair[0], id_pair[1], id_pair[2], id_pair[3], id_pair[4], id_pair[5], id_pair[6], id_pair[8], id_pair[9]
    # 获取传入的标的对的行情数据
    expand_rate, shrink_rate, long_buy_price, short_sell_price, long_sell_price, short_buy_price \
        = premium_rate(id_pair)

    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    usdt_result = accountAPI.get_account('USDT')
    usdt_result = float(usdt_result['new_coin_1h'][0]['details'][0]['availEq'])
    print(usdt_result)
    short_id = short_instid.split('-', 3)
    if short_id[1] == 'USDT':
        max_results = max_result(id_pair, usdt_result, long_sell_price*usdt_percost, flag)
    elif short_id[1] == 'USD':
        max_results = max_result(id_pair, usdt_result, usd_percost, flag)
    max_num = max_results[0]
    lever = max_results[1]
    print(max_num, lever)

    avail_num = 0
    # 判断资金足够
    if avail_num < number * 2:
        signal = 'open eq is not enough'
    else:
        # 打印数据
        print('\n#############################')
        print('最大双边可开张数: {}张'.format(int(avail_num)), 'lever: {}'.format(lever))
        print('现开收缩仓溢价率: {}%  触发需高于: {}%'.format(round(shrink_rate * 100, 3),
                                                 round(shrink_in_rate * 100, 3)))
        print('现开收缩仓溢价率: {}%  触发需低于: {}%'.format(round(expand_rate * 100, 3),
                                                 round(expand_in_rate * 100, 3)))
        # 判断利率达标
        if shrink_rate > shrink_in_rate:
            signal = 'open shrink'
        elif expand_rate < expand_in_rate:
            signal = 'open expand'
        else:
            signal = 'waiting for in chance...'
    print('{}=={}  开仓信号:'.format(short_instid, long_instid), signal,
          '\n##########################\n')
    return signal, [long_buy_price, short_sell_price, long_sell_price, short_buy_price]


def out_signal(id_pair):
    """
    平仓
    """
    global signal
    position = get_position(id_pair)
    short_instid, long_instid, shrink_in_rate, expand_in_rate, shrink_out_rate, expand_out_rate, \
        = id_pair[0], id_pair[1], id_pair[2], id_pair[3], id_pair[4], id_pair[5]
    if position == 0:
        signal = 'no position'
    else:
        expand_rate, shrink_rate, long_buy_price, short_sell_price, long_sell_price, short_buy_price \
            = premium_rate(id_pair)
        print('现平收缩仓溢价率: {}%  触发需低于: {}%'.format(round(expand_rate * 100, 3),
                                                 round(shrink_out_rate * 100, 3)))
        print('现平收扩张溢价率: {}%  需要溢价率: {}%'.format(round(shrink_rate * 100, 3),
                                                 round(expand_out_rate * 100, 3)))
        # profits_calculate(long_buy_price, short_sell_price, long_sell_price, short_buy_price)
        if position < 0:
            if expand_rate < shrink_out_rate:
                signal = 'close shrink'
            else:
                signal = 'waiting for out chance...'
        elif position > 0:
            if shrink_rate > expand_out_rate:
                signal = 'close expand'
            else:
                signal = 'waiting for out chance...'
    print('******************* {}=={}  平仓信号:'.format(short_instid, long_instid), signal,
          '\n-------------------')
    return signal


if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    first_lever_list = {100, 66, 50, 40, 33}
    second_lever_list = [75, 50, 40, 33]
    # 短期标的，长期标的，shrink进场率，expand进场率，shrink出场率，expand出场率，usdt买入张数，usd倍率，usdt合约价值，币本位合约价值
    instid_pair = ['ETH-USDT-SWAP', 'ETH-USDT-210416', 0.01, -0.01, 0, 0, 10, 6, 0.1, 10]
    a = in_signal(simulate_message, instid_pair, second_lever_list)
