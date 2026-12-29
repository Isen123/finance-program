import pandas as pd
import urllib3
import os
import requests
import time

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)

"""
爬取bnc的永续合约和现货k线
"""


def get_one_kline_part(name, endT, bar):
    while True:
        try:
            url = (r'https://www.binance.com/fapi/v1/continuousKlines?endTime={}&limit=1500&pair={}&'
                   r'contractType=PERPETUAL&interval={}'.format(endT * 1000 - 1, name, bar))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            try:
                msg = data['msg']
                # print(msg)
            except:
                msg = 'yes'
            if not data or msg == 'Invalid pair.':
                df = pd.DataFrame()
            else:
                df = pd.DataFrame(data)
                df.rename(columns={0: 'time'}, inplace=True)
                # 整理df,将时间戳转化为时间格式
                newTimeList0 = []
                for index, row in df.iterrows():
                    timeStamp = int(str(row['time'])[:10])
                    # print(timeStamp)
                    timeArray = time.localtime(timeStamp)
                    otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                    newTimeList0.append(otherStyleTime)
                # 将时间列表融合进dataframe
                df_newTime = pd.DataFrame(newTimeList0)
                df = pd.concat([df, df_newTime], axis=1)
                del df['time']
                df.rename(columns={0: 'time'}, inplace=True)
                df.rename(columns={1: 'open', 2: 'high', 3: 'low', 4: 'close', 5: 'volume', 7: 'amount'}, inplace=True)
                del df[6], df[8], df[9], df[10], df[11]
                print('get {} {} {}——{}'.format(name, bar, df.iloc[0]['time'], df.iloc[-1]['time']))
            # print(df)
            return df, msg
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry kline................................')


def get_one_kline(name, bar):
    spider_fragment_num = -1
    df = pd.DataFrame()
    endT = 3000000000
    while True:
        spider_fragment_num += 1
        df_part, msg = get_one_kline_part(name, endT, bar)
        # print(df_part)
        if df_part.empty:
            break
        df_part_open = df_part.loc[0, 'time']
        endT = time.strptime(df_part_open, "%Y-%m-%d %H:%M:%S")
        endT = int(time.mktime(endT))
        df = df_part._append(df, ignore_index=True)
    # print(df)
    return df, msg


def get_all_swap_name():
    url = r'https://www.binance.com/fapi/v1/exchangeInfo?showall=false'
    data = requests.get(url, verify=False).json()
    data = data['symbols']
    # print(data)
    df = pd.DataFrame(data)
    #只保留usdt本位合约
    df = df[df['quoteAsset'] == 'USDT']
    #只保留交易中的合约
    df = df[df['status'] == 'TRADING']
    # 只保留永续合约
    df = df[df['contractType'] == 'PERPETUAL']
    # print(df)
    # 收集所有合约基本信息的名字
    clean_swap_list = list(df['symbol'])
    # clean_swap_list=clean_swap_list[::-1]
    return clean_swap_list


def get_all_swap(bar_list, clean_swap_list=None):
    if clean_swap_list is None:
        clean_swap_list = get_all_swap_name()
    print(clean_swap_list)
    not_exist_list = []
    for bar in bar_list:
        for num in range(0, len(clean_swap_list)):
            print('{}/{}正在爬取{} {}'.format(num, len(clean_swap_list), bar, clean_swap_list[num]))
            df, msg = get_one_kline(clean_swap_list[num], bar)
            print(df)
            if msg == "Invalid pair.":
                not_exist_list.append(clean_swap_list[num])
            else:
                way = (r'D:\python\financial engineer\AAA_database\data\btc_'
                       r'bnc\swap\all_swap\{}'.format(bar))
                try:
                    os.makedirs(way)
                except:
                    pass
                df.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')
            print('not_exist_list:{}'.format(not_exist_list))


if __name__ == '__main__':
    # print(get_all_swap_name())
    # print(get_one_kline_part('SOLUSDT', 3621292400, '1d'))
    # print(get_one_kline('WLFIUSDT', '4h'))
    # get_all_swap(['1m', '5m'], ['BTCUSDC', 'BTCUSDT', 'ETHUSDC', 'ETHUSDT', 'SOLUSDC', 'SOLUSDT'])
    get_all_swap(['1d'])  #'1d', '4h', '1h', '15m'
