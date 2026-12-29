import pandas as pd
import urllib3
import requests
import time
import os

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 10)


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


def get_one_eliteLSOIRatio(name, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.binance.com/futures/data/topLongShortPositionRatio?symbol={}&period={}&'
                   r'limit=1000&endTime=1972150400000'.format(name, bar))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            df = pd.DataFrame(data)
            # print(df)
            # 整理df,将时间戳转化为时间格式
            newTimeList0 = []
            for index, row in df.iterrows():
                timeStamp = int(str(row['timestamp'])[:10])
                # print(timeStamp)
                timeArray = time.localtime(timeStamp)
                otherStyleTime = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
                newTimeList0.append(otherStyleTime)
            # 将时间列表融合进dataframe
            df_newTime = pd.DataFrame(newTimeList0)
            df = pd.concat([df, df_newTime], axis=1)
            del df['timestamp']
            df.rename(columns={0: 'time'}, inplace=True)
            df.rename(columns={'longAccount': 'longR', 'shortAccount': 'shortR', 'longShortRatio': 'eLSOI'}
                      , inplace=True)
            #将新df融进旧df
            try:
                df0 = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_bnc\eliteLSOIRatio\{}\{}'.format(bar, name))
            except:
                df0 = pd.DataFrame()
            # print(df0)
            # print(df)
            if not df0.empty:
                df['time'] = pd.to_datetime(df['time'])
                df0['time'] = pd.to_datetime(df0['time'])
                segmentT = df.iloc[0]['time']
                # print(segmentT)
                dfx=df0[df0['time'] < segmentT]
                # print(dfx)
                df = pd.concat([dfx, df],axis=0)
                # print(df)
                df.reset_index(inplace=True, drop=True)
            # print(df)
            return df
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry get_one_eliteLSAccountRatio................................')


def get_all(bar_list):
    clean_swap_list = get_all_swap_name()
    print(clean_swap_list)
    not_exist_list = []
    for bar in bar_list:
        for num in range(0, len(clean_swap_list)):
            print('{}/{}爬取{} {}：'.format(num + 1, len(clean_swap_list), clean_swap_list[num], bar))
            df2 = get_one_eliteLSOIRatio(clean_swap_list[num], bar)
            print(df2)
            #储存eLSOI
            way = (r'D:\python\financial engineer\AAA_database\data\btc_bnc\elit'
                   r'eLSOIRatio\{}'.format(bar))
            try:
                os.makedirs(way)
            except:
                pass
            df2.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # get_all_swap_name()
    # get_one_eliteLSOIRatio('ETHUSDT', '1d')
    get_all(['1d']) #'1d', '4h', '1h'
