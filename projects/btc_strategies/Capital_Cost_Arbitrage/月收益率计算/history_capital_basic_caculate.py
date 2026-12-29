import os
import okex.Public_api as Public
import pandas as pd
import datetime
import time
from urllib.request import urlopen

pd.set_option('expand_frame_repr', False)


# pd.set_option('display.max_rows', 5000)


def intTodatetime(intValue):
    if len(str(intValue)) == 10:
        # 精确到秒
        timeValue = time.localtime(intValue)
        tempDate = time.strftime("%Y-%m-%d %H:%M:%S", timeValue)
        datetimeValue = datetime.datetime.strptime(tempDate, "%Y-%m-%d %H:%M:%S")
    elif 10 < len(str(intValue)) and len(str(intValue)) < 15:
        # 精确到毫秒
        k = len(str(intValue)) - 10
        timetamp = datetime.datetime.fromtimestamp(intValue / (1 * 10 ** k))
        datetimeValue = timetamp.strftime("%Y-%m-%d %H:%M:%S.%f")
    else:
        return -1
    return datetimeValue


def calculate_profit(real_message, contract):
    global max_lever, real_lever
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)
    result = publicAPI.funding_rate_history('{}'.format(contract))
    result = result['new_coin_1h']
    df = pd.DataFrame(result)
    df = df.iloc[::-1]

    # 选择时间段#############################################
    df = df.tail(45)
    # df = df.head(45)


    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx', index=False)
    df = pd.read_csv(r'/financial engineer/OKEx/dfx')
    df = df[['fundingTime', 'instId', 'realizedRate']]
    # 获取交易产品基础信息  Get instrument
    coinName = contract.split('-', 2)
    basic_result = publicAPI.get_instruments('SPOT')['new_coin_1h']
    basic_result = str(basic_result)
    basic_result = eval(basic_result)
    basic_df = pd.DataFrame(basic_result)
    # basic_df['lever'].fillna(2, inplace=True)
    for i in range(0, basic_df.shape[0]):
        coin = basic_df.iloc[i]['instId']
        if coin == '{}-{}'.format(coinName[0], coinName[1]):
            max_lever = int(basic_df.iloc[i]['lever'])
    if max_lever == 10:
        real_lever = 8.9
    elif max_lever == 5:
        real_lever = 4.7
    # 计算获利
    df['percent'] = df['realizedRate'] * 100-0.02
    df['onceProfit'] = (df['realizedRate']-0.0002) * real_lever + 1
    for i in range(0, df.shape[0]):
        times = df.iloc[i]['fundingTime']
        times = intTodatetime(times)
        df.loc[i, 'fundingTime'] = times
    df['cum earn'] = df['onceProfit'].cumprod()
    return df.iloc[-1]['cum earn'], df


if __name__ == '__main__':
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    a = calculate_profit(real_message, 'ATOM-USDT-SWAP')
    print(a[1])
    print(a[0])
