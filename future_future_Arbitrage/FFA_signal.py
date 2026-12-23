import okex.Market_api as Market
import pandas as pd
import okex.Account_api as Account
import okex.Public_api as Public
from Hedge_Arbitrage.lever_data.Lever_list_operate import lever_list_operates

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def premium_rate(id_pair):
    global signal
    # 数据获取
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    instid = id_pair[0]
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], \
                                               real_message[2], real_message[3], real_message[4]
    marketAPI = Market.MarketAPI(api_key, secret_key, passphrase, False, flag)
    result = marketAPI.get_tickers('FUTURES', instid)['new_coin_1h']
    futures_df = pd.DataFrame(result)
    for i in range(0, futures_df.shape[0]):
        instId = futures_df.loc[i, 'instId']
        future_time = instId.split('-', 3)[2]
        future_time = '20{}-{}-{}'.format(future_time[0:2], future_time[2:4], future_time[4:6])
        futures_df.loc[i, 'time'] = future_time
    futures_df = futures_df.sort_values(by='time')
    futures_df = futures_df.reset_index(drop=True)
    short_tiker = dict(futures_df.iloc[0])
    long_tiker = dict(futures_df.iloc[1])
    # # 计算long与short的tiker与最近成交价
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
    expand_premium_rate = (long_sell[0] - short_buy[0]) / short_buy[0]
    shrink_premium_rate = (long_buy[0] - short_sell[0]) / short_sell[0]
    return shrink_premium_rate, expand_premium_rate, long_sell[0], short_buy[0], long_buy[0], short_sell[0]


def caculate_maxNum(message, id_pair, lever_grade, average_price, eq, pos, contract_faceValue):
    instid = id_pair[0]
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    future_lever_list = lever_list_operates(flag, '{}-FUTURES'.format(instid))
    maxAmount = float(future_lever_list.loc[lever_grade, 'maxAmount'])
    lever = float(future_lever_list.loc[lever_grade, 'maxLeverage'])
    print(pos, eq)
    used_eq = pos * contract_faceValue * average_price / lever
    print(used_eq, '\n')
    real_eq = eq + used_eq
    print(real_eq)
    contract_value = average_price * contract_faceValue
    avail_num = int(real_eq * lever / contract_value)
    return min(maxAmount, avail_num), lever


def circulate_maxNum(message, id_pair, average_price, eq, pos, contract_faceValue):
    lever_grade = 0
    caculate_maxNum_result = caculate_maxNum(message, id_pair, lever_grade, average_price, eq, pos, contract_faceValue)
    real_max_num, lever = caculate_maxNum_result
    print('\n-------------↓ 杠杆测算 ↓----------------')
    print('第 {} 级 {} 倍杠杆——最大 {} 张'.format(lever_grade + 1, lever, real_max_num))
    while True:
        lever_grade += 1
        caculate_maxNum_result2 = caculate_maxNum(message, id_pair, lever_grade, average_price, eq, pos,
                                                  contract_faceValue)
        real_max_num2, lever2 = caculate_maxNum_result2
        '''判断下级开量是否大于上级,若是，则进入下一步判断'''
        if real_max_num2 > real_max_num:
            # 判断下级是否触及底线，若触及则停止
            if lever2 <= 50:
                print('杠杆计算结果(触底)：')
                print('第 {} 级 {} 倍杠杆——最大 {} 张'.format(lever_grade + 1, lever2, real_max_num2))
                print('-------------↑ 杠杆测算 ↑----------------\n')
                return lever2, real_max_num2
            else:
                real_max_num, lever = real_max_num2, lever2
                # print('第 {} 级 {} 倍杠杆——最大 {} 张'.format(lever_grade + 2, lever, real_max_num))
        else:
            # print('第 {} 级 {} 倍杠杆——最大 {} 张'.format(lever_grade + 2, lever2, real_max_num2))
            print('杠杆计算结果：')
            print('第 {} 级 {} 倍杠杆——最大 {} 张'.format(lever_grade, lever, real_max_num))
            print('-------------↑ 杠杆测算 ↑----------------')
            return lever, real_max_num


def adjust_lever_basic(message, short_id, long_id, lever):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI.set_leverage(instId=short_id, lever=lever, mgnMode='cross')
    accountAPI.set_leverage(instId=long_id, lever=lever, mgnMode='cross')


def get_basic_message(message, id_pair):
    """检测仓位"""
    global pos
    instid, once_num, expand_judge_rate, shrink_judge_rate = id_pair[0], id_pair[1], id_pair[2], id_pair[3]
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)

    all_position = accountAPI.get_positions()['new_coin_1h']
    position_df = pd.DataFrame(all_position)
    if not list(position_df):
        pos = 0
    else:
        for i in range(0, position_df.shape[0]):
            instId = position_df.loc[i, 'instId']
            future_time = instId.split('-', 3)[2]
            future_time = '20{}-{}-{}'.format(future_time[0:2], future_time[2:4], future_time[4:6])
            position_df.loc[i, 'time'] = future_time
        position_df = position_df.sort_values(by='time')
        position_df = position_df.reset_index(drop=True)
        for i in range(0, position_df.shape[0]):
            instId = position_df.loc[i, 'instId']
            contract_name = instId.split('-', 3)
            contract_name = '{}-{}'.format(contract_name[0], contract_name[1])
            if contract_name == instid:
                pos = int(position_df.loc[i, 'pos']) * 2
                break
    swap_result = publicAPI.get_instruments('SWAP', instId='{}-SWAP'.format(instid))['new_coin_1h'][0]
    contract_faceValue = float(swap_result['ctVal'])
    return pos, contract_faceValue


def signal(message, id_pair, pos, contract_faceValue, act=False):
    """
    入场信号
    """
    global in_sig, out_sig, toward
    '''解码'''
    instid, once_num, expand_judge_rate, shrink_judge_rate, out_judge_rate = id_pair[0], id_pair[1], id_pair[2], \
                                                                             id_pair[3], id_pair[4]
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    if pos > 0:
        toward = 'shrinking'
    elif pos < 0:
        toward = 'expanding'
    elif pos == 0:
        toward = 'no'
    pos = abs(pos)
    '''调用基础函数'''
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    marketAPI = Market.MarketAPI(api_key, secret_key, passphrase, False, flag)
    '''计算现价及最佳杠杆等'''
    # 获取可用权益
    usdt_result = accountAPI.get_account('USDT')
    usdt_result = float(usdt_result['new_coin_1h'][0]['details'][0]['availEq']) * 0.95
    # 获取并整理合约df
    result = marketAPI.get_tickers('FUTURES', instid)['new_coin_1h']
    futures_df = pd.DataFrame(result)
    for i in range(0, futures_df.shape[0]):
        instId = futures_df.loc[i, 'instId']
        future_time = instId.split('-', 3)[2]
        future_time = '20{}-{}-{}'.format(future_time[0:2], future_time[2:4], future_time[4:6])
        futures_df.loc[i, 'time'] = future_time
    futures_df = futures_df.sort_values(by='time')
    futures_df = futures_df.reset_index(drop=True)
    # 用df计算粗略现价（用于计算开仓量）
    average_price = (float(futures_df.loc[0, 'last']) + float(futures_df.loc[1, 'last'])) / 2
    # 获取id的名字
    short_id = futures_df.loc[0, 'instId']
    long_id = futures_df.loc[1, 'instId']
    # 计算最佳可开量与杠杆
    lever, real_max_num = circulate_maxNum(message, id_pair, average_price, usdt_result, pos, contract_faceValue)
    '''调整杠杆'''
    print('\n\n-------------↓ 杠杆调整 ↓----------------')
    if act == False:
        print('实验阶段，不调整杠杆！')
    elif pos != 0:
        print('已有仓位，不调整杠杆！')
    else:
        print('调整杠杆：')
        adjust_lever_basic(message, short_id, long_id, lever)
        print('杠杆调整完成！')
    shrink_rate, expand_rate, long_sell_price, short_buy_price, long_buy_price, short_sell_price \
        = premium_rate(id_pair)
    print('-------------↑ 杠杆调整 ↑----------------\n\n')
    '''获取精确报现价及差价率'''

    print('-------------↓ 开仓情况 ↓----------------')
    print('已开 {}/{} 张！！！！！！！！！！！！！'.format(pos, real_max_num))
    print('扩张判断利率：< {}%，扩张实际利率：{}%'.format(round(expand_judge_rate * 100, 6), round(expand_rate * 100, 3)))
    print('收缩判断利率：>  {}%，收缩实际利率：{}%'.format(round(shrink_judge_rate * 100, 6), round(shrink_rate * 100, 3)))
    if real_max_num - pos < once_num * 2:
        print('仓位已满或资金不足！')
        in_sig = 'no'
    else:
        if expand_judge_rate >= expand_rate:
            print('发出扩张信号！')
            in_sig = 'expand'
        elif shrink_judge_rate <= shrink_rate:
            print('发出收缩信号！')
            in_sig = 'shrink'
        else:
            print('没有进场信号！')
            in_sig = 'no'
    if pos == 0:
        print('无仓位，无需判断清仓！')
        out_sig = 'no'
    else:
        if out_judge_rate >= expand_rate and toward == 'shrinking':
            print('发出平收信号！')
            out_sig = 'out shrink'
        elif out_judge_rate <= shrink_rate and toward == 'expanding':
            print('发出平扩信号！')
            out_sig = 'out expand'
        else:
            print('没有出场信号！')
            out_sig = 'no'
    print('-------------↑ 开仓情况 ↑----------------\n')
    return in_sig, out_sig, short_id, long_id, lever


if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    # id名，单次买入量，expand率，shrink率，out利率
    instid_pair = ['BTC-USDT', 100, -0.015, -0.005, -0.010]
    pos, contract_faceValue = get_basic_message(simulate_message, instid_pair)
    signal(simulate_message, instid_pair, pos, contract_faceValue)
