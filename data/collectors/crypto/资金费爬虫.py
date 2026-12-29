import time
import requests
import pandas as pd
import urllib3
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def get_one_funding(name):
    while True:
        try:
            json_data = {
                'symbol': name,
                'page': 1,
                'rows': 100000,
            }
            response = requests.post(
                'https://www.binance.com/bapi/futures/v1/public/future/common/get-funding-rate-history',
                # headers=headers,
                json=json_data,
                verify=False,
                timeout=3
            )
            data = response.json()['data']
            # print(data)
            df = pd.DataFrame(data)
            df.rename(columns={'calcTime': 'time'}, inplace=True)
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
            # print(df)
            return df
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry funding................................')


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
    return clean_swap_list


def get_all_funding():
    clean_swap_list = get_all_swap_name()
    for num in range(400, len(clean_swap_list)):
        print('{}/{}正在爬取{}'.format(num, len(clean_swap_list),clean_swap_list[num]))
        df=get_one_funding(clean_swap_list[num])
        print(df)
        way = (r'D:\python\financial engineer\AAA_database\data\btc_bnc\funding_rate')
        try:
            os.makedirs(way)
        except:
            pass
        df.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # get_one_funding('IDOLUSDT')
    get_all_funding()