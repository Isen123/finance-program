import os
import okex.Market_api as Market
import pandas as pd
import okex.Account_api as Account
import okex.Public_api as Public
from Hedge_Arbitrage.lever_data.Lever_list_operate import lever_list_operates

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def get_coin_price(coinItem):
    # 数据获取
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    marketAPI = Market.MarketAPI(api_key, secret_key, passphrase, False, flag)
    coinCt = coinItem[0]
    result1 = marketAPI.get_ticker(coinCt)
    tikers1 = result1['new_coin_1h'][0]
    coin_sellPrice = dict(tikers1)['askPx']
    return coin_sellPrice


def adjust_lever_basic(message, coinItem, coin_lever, swap_lever):
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    coinCt, swapCt = coinItem[0], '{}-SWAP'.format(coinItem[0])
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI.set_leverage(instId=coinCt, lever=coin_lever, mgnMode='cross')
    accountAPI.set_leverage(instId=swapCt, lever=swap_lever, mgnMode='cross')


def calculate_maxNum(coinItem, message, eq, swapCt_faceValue,
                     coin_price, swap_leverGrade, coin_leverGrade, coin_avgPx, coinPositioin, swapPosition):
    """计算最高杠杆与可开量"""
    '''解码'''
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
    swapPosition=int(swapPosition)
    '''计算理论可开'''
    # 获取杠杆表
    swap_leverList = lever_list_operates(flag, swapCt)
    coin_leverList = lever_list_operates(flag, coinCt)
    # 根据lever_garde参数获取双方杠杆
    swap_lever = float(swap_leverList.iloc[swap_leverGrade]['maxLeverage'])
    coin_lever = float(coin_leverList.iloc[coin_leverGrade]['maxLeverage'])


    # 计算一手合约的价值
    oneSwapValue = coin_price * swapCt_faceValue

    # 获取当前杠杆最大限制量
    swap_maxLimit = int(swap_leverList.iloc[swap_leverGrade]['maxAmount'])
    coin_maxLimit = int(float(coin_leverList.iloc[coin_leverGrade]['quoteMaxBorrow']))

    # 计算已开额
    coin_opened_cost = round(coin_avgPx * coinPositioin, 3)
    swap_opened_cost = -swapCt_faceValue * coin_price * swapPosition

    # 计算在本杠杆下已经占用的保证金
    coin_opened_deposit = coin_opened_cost / coin_lever
    swap_opened_deposit = swap_opened_cost / swap_lever
    evail_cost = eq - coin_opened_deposit - swap_opened_deposit

    # 计算余额如何分配
    swap_avail_cost = round(evail_cost * coin_lever / (coin_lever + swap_lever), 3)
    coin_avail_cost = round(evail_cost * swap_lever / (coin_lever + swap_lever), 3)
    # print('{}杠杆测算中.............'.format(coinCt.split('-', 2)[0]))
    print('\n{}倍合约杠杆  {}倍币杠杆 ↓------------------------'.format(swap_lever,coin_lever))

    '''计算剩开量'''
    if coin_opened_deposit + swap_opened_deposit > eq:
        print('合约杠杆:{}倍   货币杠杆:{}倍   合约分摊:{}$   货币分摊:{}$'.format(swap_lever, coin_lever, swap_avail_cost,
                                                                   coin_avail_cost))
        print('当前杠杆占用额：{}$   可用额度：{}$   当前杠杆限制量过小!!!!!!!!'.format(
            round(coin_opened_deposit + swap_opened_deposit, 3), eq))
        swap_max = coin_max = 0
    else:
        print('合约杠杆:{}倍   货币杠杆:{}倍   合约分摊:{}$   货币分摊:{}$'.format(swap_lever, coin_lever, swap_avail_cost,
                                                                   coin_avail_cost))
        print('当前杠杆占用额：{}$   可用额度：{}$  当前杠杆限制量可开!!!!!!!!'.format(
            round(coin_opened_deposit + swap_opened_deposit, 3), eq))

        print('当前合约限制量：{}张  当前货币限制量：{}$'.format(swap_maxLimit, coin_maxLimit))
        print('实际合约已开量：{}张  实际货币已开量：{}$'.format(-swapPosition, coin_opened_cost))

        # 计算加杠杆理论还开量
        swap_max = int(swap_avail_cost * swap_lever / oneSwapValue)
        coin_max = round(float(coin_avail_cost * coin_lever), 3)
        print('理论合约剩开量：{}张  理论货币剩开量：{}$'.format(swap_max, coin_max))

        '''计算谁的杠杆限制另一方'''
        if coin_max > coin_maxLimit - coin_opened_cost and swap_max > swap_maxLimit + swapPosition:
            swap_limitCost = (swap_maxLimit + swapPosition) * coin_price * swapCt_faceValue
            if swap_limitCost < coin_maxLimit - coin_opened_cost:
                print('双方杠杆受限，修改币方剩开量')
                coin_maxLimit = (swap_maxLimit + swapPosition) * coin_price * swapCt_faceValue
            else:
                print('双方杠杆受限，修改合约剩开量')
                swap_maxLimit = int((coin_maxLimit - coin_opened_cost) / (coin_price * swapCt_faceValue))
        elif coin_max > coin_maxLimit - coin_opened_cost and swap_max <= swap_maxLimit + swapPosition:
            print('币杠杆受限，修改合约剩开量')
            swap_maxLimit = int((coin_maxLimit - coin_opened_cost) / (coin_price * swapCt_faceValue))
        elif coin_max <= coin_maxLimit - coin_opened_cost and swap_max > swap_maxLimit + swapPosition:
            print('合约杠杆受限，修改币方剩开量')
            coin_maxLimit = (swap_maxLimit + swapPosition) * coin_price * swapCt_faceValue
        else:
            pass
            print('双方杠杆未受限')
        # print('合约计算最大量:{}张   合约限制最大量:{}张   计算结果:{}张'.format(
        #     swap_max, swap_maxLimit, min(swap_max, swap_maxLimit)))
        # print('货币已开量:{}$   货币剩开量:{}$   货币限制量:{}$   计算结果:{}$'.format(coin_opened_cost,
        #     coin_max, coin_maxLimit, min(coin_max, coin_maxLimit),))
    print('实际合约剩开量：{}张'.format(min(swap_max, swap_maxLimit)))
    print('{}倍合约杠杆  {}倍币杠杆 ↑------------------------'.format(swap_lever,coin_lever))
    swap_max -= swapPosition
    swap_maxLimit -= swapPosition

    return swap_max, swap_maxLimit, min(swap_max, swap_maxLimit), swap_lever, \
           coin_max, coin_maxLimit, min(coin_max, coin_maxLimit), coin_lever


def circulate_coinLeverList(coinItem, message, eq, swapCt_faceValue, coin_price, swap_leverGrade, coin_avgPx,
                            coinPositioin, swapPosition):
    coin_leverGrade = 0
    calculate_maxNum_result = calculate_maxNum(coinItem, message, eq, swapCt_faceValue,
                                               coin_price, swap_leverGrade, coin_leverGrade, coin_avgPx, coinPositioin,
                                               swapPosition)
    swap_max, swap_maxLimit, swap_realMax, swap_lever = calculate_maxNum_result[0], calculate_maxNum_result[1], \
                                                        calculate_maxNum_result[2], calculate_maxNum_result[3]
    coin_max, coin_maxLimit, coin_realMax, coin_lever = calculate_maxNum_result[4], calculate_maxNum_result[5], \
                                                        calculate_maxNum_result[6], calculate_maxNum_result[7]
    while True:
        coin_leverGrade += 1
        calculate_maxNum_result2 = calculate_maxNum(coinItem, message, eq, swapCt_faceValue,
                                                    coin_price, swap_leverGrade, coin_leverGrade, coin_avgPx,
                                                    coinPositioin, swapPosition)
        swap_max2, swap_maxLimit2, \
        swap_realMax2, swap_lever2 = calculate_maxNum_result2[0], calculate_maxNum_result2[1], \
                                     calculate_maxNum_result2[2], calculate_maxNum_result2[3]
        coin_max2, coin_maxLimit2, \
        coin_realMax2, coin_lever2 = calculate_maxNum_result2[4], calculate_maxNum_result2[5], \
                                     calculate_maxNum_result2[6], calculate_maxNum_result2[7]

        if swap_realMax2 > swap_realMax:
            swap_max, swap_maxLimit, swap_realMax, swap_lever = swap_max2, swap_maxLimit2, swap_realMax2, swap_lever2
            coin_max, coin_maxLimit, coin_realMax, coin_lever = coin_max2, coin_maxLimit2, coin_realMax2, coin_lever2
        else:
            print('\n{}标的{}倍合约杠杆循环，最优结果：'.format(coinItem[0].split('-', 1)[0], swap_lever))
            print('合约杠杆:{}倍  币杠杆:{}倍  合约最大可开:{}张'.format(swap_lever, coin_lever, min(swap_max, swap_maxLimit)))
            break
    return swap_max, swap_maxLimit, swap_realMax, swap_lever, \
           coin_max, coin_maxLimit, coin_realMax, coin_lever


def aotoCalculateLever(coinItem, message, eq, swapCt_faceValue, coin_price, coin_avgPx, coinPositioin, swapPosition):
    swap_leverGrade = 0
    coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
    circulate_coinLeverList_result = circulate_coinLeverList(coinItem, message, eq, swapCt_faceValue, coin_price,
                                                             swap_leverGrade, coin_avgPx, coinPositioin, swapPosition)
    swap_max, swap_maxLimit, \
    swap_realMax, swap_lever = circulate_coinLeverList_result[0], circulate_coinLeverList_result[1], \
                               circulate_coinLeverList_result[2], circulate_coinLeverList_result[3]
    coin_max, coin_maxLimit, \
    coin_realMax, coin_lever = circulate_coinLeverList_result[4], circulate_coinLeverList_result[5], \
                               circulate_coinLeverList_result[6], circulate_coinLeverList_result[7]

    while True:
        swap_leverGrade += 1
        circulate_coinLeverList_result2 = circulate_coinLeverList(coinItem, message, eq, swapCt_faceValue, coin_price,
                                                                  swap_leverGrade, coin_avgPx, coinPositioin,
                                                                  swapPosition)
        swap_max2, swap_maxLimit2, \
        swap_realMax2, swap_lever2 = circulate_coinLeverList_result2[0], circulate_coinLeverList_result2[1], \
                                     circulate_coinLeverList_result2[2], circulate_coinLeverList_result2[3]
        coin_max2, coin_maxLimit2, \
        coin_realMax2, coin_lever2 = circulate_coinLeverList_result2[4], circulate_coinLeverList_result2[5], \
                                     circulate_coinLeverList_result2[6], circulate_coinLeverList_result2[7]
        if swap_realMax2 > swap_realMax:
            swap_max, swap_maxLimit, swap_realMax, swap_lever = swap_max2, swap_maxLimit2, swap_realMax2, swap_lever2
            coin_max, coin_maxLimit, coin_realMax, coin_lever = coin_max2, coin_maxLimit2, coin_realMax2, coin_lever2
        else:
            print('{}多种合约杠杆倍数最优再循环，最优结果：'.format(coinCt.split('-', 1)[0]))
            print('合约杠杆:{}倍  币杠杆:{}倍  合约最大可开:{}张'.format(swap_lever, coin_lever, min(swap_max, swap_maxLimit)))
            break

    return min(swap_max, swap_maxLimit), coin_lever, swap_lever


def in_sig(coinItem_list, coinItem, message, if_imp):
    global max_lever, real_lever, lever_garde
    '''解码'''
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    coinCt, swapCt, onceOpenNumber = coinItem[0], '{}-SWAP'.format(coinItem[0]), coinItem[1]
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    print('-------------------↓ {} ↓-------------------\n'.format(coinCt.split('-', 1)[0]))
    # 获取币价
    coin_price = float(get_coin_price(coinItem))
    # 获取合约面值
    swap_result = publicAPI.get_instruments('SWAP', instId=swapCt)['new_coin_1h'][0]
    swapCt_faceValue = float(swap_result['ctVal'])
    """计算还可开仓量"""
    # 查询权益
    usdt_result = accountAPI.get_account('USDT')
    availEq = float(usdt_result['new_coin_1h'][0]['details'][0]['availEq'])

    all_position = accountAPI.get_positions()['new_coin_1h']
    position_df = pd.DataFrame(all_position)

    in_list_occupy = 0
    opened_dict = {}
    # 计算开仓表
    for i in range(0, position_df.shape[0]):
        instId = position_df.loc[i, 'instId']
        instId_sp = instId.split('-', 2)[-1]
        if instId_sp == 'USDT':
            swap_instId = '{}-SWAP'.format(instId)
            swap_imr = float(position_df[position_df['instId'] == swap_instId]['imr'])
            coin_imr = float(position_df.loc[i, 'imr'])
            imr = swap_imr + coin_imr
            opened_dict[instId] = imr
            for coinItems in coinItem_list:
                if coinItems[0] == instId:
                    in_list_occupy += opened_dict[instId]
    coinItem_number = len(coinItem_list)
    average_occupy = round((availEq + in_list_occupy) / coinItem_number * 0.99, 3)
    try:
        open_occupy = round(opened_dict[coinItem[0]], 3)
        swapPosition = float(position_df[position_df['instId'] == swapCt]['pos'])
        coin_avgPx = float(position_df[position_df['instId'] == coinCt]['avgPx'])
        coinPositioin = float(position_df[position_df['instId'] == coinCt]['availPos'])
    except:
        open_occupy = swapPosition = coin_avgPx = coinPositioin = 0
    eq = round(average_occupy - open_occupy, 3)
    print('\n预开表：{}'.format(coinItem_list))
    aotoCalculateLever_result = aotoCalculateLever(coinItem, message, average_occupy, swapCt_faceValue, coin_price,
                                                   coin_avgPx, coinPositioin, swapPosition)
    maxNum, coin_lever, swap_lever = aotoCalculateLever_result[0], \
                                     aotoCalculateLever_result[1], aotoCalculateLever_result[2]
    if if_imp == 'imp':
        '''调整杠杆'''
        print('杠杆调整：')
        adjust_lever_basic(message, coinItem, coin_lever, swap_lever)
        print('杠杆调整完成！\n')
    else:
        print('测试阶段，不调整杠杆\n')
    '''计算，打印结果'''
    availableNum = maxNum + swapPosition
    print('合约量计算结果：')
    print('{}已占：{}/{}$   剩余额度：{}$'.format(coinCt.split('-', 1)[0], open_occupy, average_occupy, eq))
    print('已开：{}/{}张\n'.format(int(-swapPosition), maxNum))
    print('-------------------↑ {} ↑-------------------\n'.format(coinCt.split('-', 1)[0]))
    return availableNum, swapCt_faceValue


if __name__ == '__main__':
    simulate_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '2']
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    coinItem_list = [['ATOM-USDT', 2], ['CFX-USDT', 4], ['TORN-USDT', 10], ['DORA-USDT', 10], ['SAND-USDT', 5]]
    coinItem_number = len(coinItem_list)
    for coinItem in coinItem_list:
        in_sig(coinItem_list, coinItem, real_message, 'not imp')
