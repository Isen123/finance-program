import os
from CSA_order_operate import shrink_in, out
from CSA_signal import in_sig
import pandas as pd
import okex.Account_api as Account
import okex.Public_api as Public
import time

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def overspend(coinItem_list, position_df, opened_dict, availEq, the_time):
    # 计算列表中开仓占用量
    global in_list_occupy
    in_list_occupy = 0
    for i in range(0, position_df.shape[0]):
        instId = position_df.loc[i, 'instId']
        instId_sp = instId.split('-', 2)[-1]
        if instId_sp == 'USDT':
            swap_instId = '{}-SWAP'.format(instId)
            swap_imr = float(position_df[position_df['instId'] == swap_instId]['imr'])
            coin_imr = float(position_df.loc[i, 'imr'])
            imr = swap_imr + coin_imr
            opened_dict[instId] = imr
            for coinItem in coinItem_list:
                if coinItem[0] == instId:
                    in_list_occupy += opened_dict[instId]
    coinItem_number = len(coinItem_list)
    average_occupy = round((availEq + in_list_occupy) / coinItem_number, 3)

    print('\n第{}次剔除超支前预开表：{}'.format(the_time, coinItem_list))
    print('平均可占：{}'.format(average_occupy))
    print('------')
    new_coinItem_list = coinItem_list[:]
    # 判断超支的剔出
    for coinItem in coinItem_list:
        try:
            open_occupy = round(opened_dict[coinItem[0]], 3)
        except:
            open_occupy = 0
        print('{}占用：{}'.format(coinItem[0], open_occupy))
        if open_occupy > average_occupy:
            new_coinItem_list.remove(coinItem)
            print('{}超支，剔出预开列'.format(coinItem[0]))
            print('------')
        else:
            print('{}未超支'.format(coinItem[0]))
            print('------')
    print('第{}次剔除超支后预开列表：{}'.format(the_time, new_coinItem_list))
    return new_coinItem_list


def inspect_position(coinItem_list, message):
    global in_list_occupy
    api_key, secret_key, passphrase, f, flag = message[0], message[1], \
                                               message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    usdt_result = accountAPI.get_account('USDT')
    availEq = float(usdt_result['new_coin_1h'][0]['details'][0]['availEq'])
    opened_dict = {}
    '''计算是否有未考虑的开仓合约'''
    all_position = accountAPI.get_positions()['new_coin_1h']
    position_df = pd.DataFrame(all_position)
    the_time = 1
    while True:
        new_coinItem_list = overspend(coinItem_list, position_df, opened_dict, availEq, the_time)
        if new_coinItem_list == coinItem_list:
            print('超支剔除完成')
            break
        else:
            the_time += 1
            coinItem_list = new_coinItem_list
    print('最终列表：', new_coinItem_list)
    return new_coinItem_list


def in_implement(coinItem_list, message):
    """开仓函数"""
    '''调用函数检查超支'''
    new_coinItem_list = inspect_position(coinItem_list, message)
    coinItem_number = len(new_coinItem_list)
    for coinItem in new_coinItem_list:
        '''计算下单次数'''
        coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
        in_sig_result = in_sig(coinItem_list, coinItem, message, 'imp')
        availableNum = in_sig_result[0]
        swapCt_faceValue = in_sig_result[1]
        open_time = int(availableNum / onceOpenNumber)
        print('{}单次开量：{}  可开次：{}\n'.format(coinCt.split('-', 1)[0], onceOpenNumber, open_time))
        '''下单'''
        # 若open_time是0或负数，则循环不会触发
        for i in range(open_time):
            print('{}第{}/{}次开仓下单：'.format(coinCt.split('-', 1)[0], i + 1, open_time))
            shrink_in(message, coinItem, swapCt_faceValue)
            time.sleep(0.5)


def out_implement(coinItem_list, message):
    """平仓函数"""
    # 解码信息参数
    api_key, secret_key, passphrase, f, flag = \
        message[0], message[1], message[2], message[3], message[4]
    '''调用函数'''
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)
    for coinItem in coinItem_list:
        # 解码币参数
        coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
        # 获取合约面值
        swap_result = publicAPI.get_instruments('SWAP', instId=swapCt)['new_coin_1h'][0]
        swapCt_faceValue = float(swap_result['ctVal'])
        '''计算下单次数'''
        try:
            swap_pos = float(accountAPI.get_positions(instId=swapCt)['new_coin_1h'][0]['pos'])
        except:
            swap_pos = 0
        out_time = int(-swap_pos / onceOpenNumber)
        print('{}单次平量：{}  可平次：{}'.format(coinCt.split('-', 1)[0], onceOpenNumber, out_time))
        '''下单'''
        for i in range(out_time):
            print('{}第{}/{}次平仓下单：'.format(coinCt.split('-', 1)[0], i + 1, out_time))
            out(message, coinItem, swapCt_faceValue)
            time.sleep(0.5)


if __name__ == '__main__':
    simulate_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '2']
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    # coinItem_list = [['BTC-USDT', 2], ['ETH-USDT', 3], ['TRX-USDT', 5]]
    coinItem_list = [['CFX-USDT', 4], ['TORN-USDT', 10], ['DORA-USDT', 10], ['SAND-USDT', 5], [['ATOM-USDT', 5]]]
    in_implement(coinItem_list, real_message)
    # out_implement(coinItem_list, simulate_message)
