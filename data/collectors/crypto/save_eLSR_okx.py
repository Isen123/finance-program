import pandas as pd
import urllib3
import os
import requests
import time
from btc.save_history_okx import get_all_swap_name

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 10)


def get_one_eliteLSAccountRatio(name, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.okx.com/priapi/v5/rubik/public/stat/indicators?bar={}&instId={}&unit=1&'
                   r'limit=999999999&before=1521292400000&indicators=eliteLSAccountRatio'.format(big_bar, name))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            data = data['data']['eliteLSAccountRatio']
            df = pd.DataFrame(data)
            # print(data)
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
            #倒序
            df = df.reindex(index=df.index[::-1])
            df.reset_index(inplace=True, drop=True)
            df.rename(columns={1: 'longR', 2: 'shortR', 3: 'eLSA'}, inplace=True)
            #拼接程序
            df_old = pd.read_csv(r'D:\python\financial engineer\AAA_database\data\btc_okx\eliteLSAc'
                                 r'countRatio\{}\{}'.format(bar, name))
            df['time'] = pd.to_datetime(df['time'])
            df_old['time'] = pd.to_datetime(df_old['time'])
            df_old=df_old[:-2]
            last_time = df_old['time'].max()
            df_new = df[df['time'] > last_time]
            df_result = pd.concat([df_old, df_new], ignore_index=True)
            # print(df_old)
            # print(df)
            # print(df_new)
            print(df_result)
            return df_result
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry get_one_eliteLSAccountRatio................................')


def get_one_eliteLSOIRatio(name, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.okx.com/priapi/v5/rubik/public/stat/indicators?bar={}&instId={}&unit=1&'
                   r'limit=999999999&before=1521292400000&indicators=eliteLSOIRatio'.format(big_bar, name))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            data = data['data']['eliteLSOIRatio']
            df = pd.DataFrame(data)
            # print(data)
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
            # 倒序
            df = df.reindex(index=df.index[::-1])
            df.reset_index(inplace=True, drop=True)
            df.rename(columns={1: 'longR', 2: 'shortR', 3: 'eLSOI'}, inplace=True)
            # 拼接程序
            df_old = pd.read_csv(r'D:\python\financial engineer\AAA_database\data\btc_'
                                 r'okx\eliteLSOIRatio\{}\{}'.format(bar, name))
            df['time'] = pd.to_datetime(df['time'])
            df_old['time'] = pd.to_datetime(df_old['time'])
            df_old = df_old[:-2]
            last_time = df_old['time'].max()
            df_new = df[df['time'] > last_time]
            df_result = pd.concat([df_old, df_new], ignore_index=True)
            # print(df_old)
            # print(df)
            # print(df_new)
            print(df_result)
            return df_result
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry get_one_eliteLSOIRatio................................')


def get_one_LSAccountRatio(name, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.okx.com/priapi/v5/rubik/public/stat/indicators-all-units?bar={}&instId={}&'
                   r'limit=999999999&before=1521292400000&indicators=LSAccountRatio').format(big_bar, name)
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            data = data['data']['LSAccountRatio']['DEF']
            df = pd.DataFrame(data)
            # print(data)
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
            #倒序
            df = df.reindex(index=df.index[::-1])
            df.reset_index(inplace=True, drop=True)
            df.rename(columns={1: 'longR', 2: 'shortR', 3: 'LSA'}, inplace=True)
            # 拼接程序
            df_old = pd.read_csv(r'D:\python\financial engineer\AAA_database\data\btc'
                                 r'_okx\LSAccountRatio\{}\{}'.format(bar, name))
            df['time'] = pd.to_datetime(df['time'])
            df_old['time'] = pd.to_datetime(df_old['time'])
            df_old = df_old[:-2]
            last_time = df_old['time'].max()
            df_new = df[df['time'] > last_time]
            df_result = pd.concat([df_old, df_new], ignore_index=True)
            # print(df_old)
            # print(df)
            # print(df_new)
            print(df_result)
            return df_result
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry get_one_LSAccountRatio................................')


def get_all(bar_list):
    clean_swap_list = get_all_swap_name()[2]
    print(clean_swap_list)
    not_exist_list = []
    for bar in bar_list:
        for num in range(0, len(clean_swap_list)):
            print('{}/{}爬取{} {}：'.format(num + 1, len(clean_swap_list), clean_swap_list[num], bar))
            df1 = get_one_eliteLSAccountRatio(clean_swap_list[num], bar)
            df2 = get_one_eliteLSOIRatio(clean_swap_list[num], bar)
            df3 = get_one_LSAccountRatio(clean_swap_list[num], bar)
            print(df1)
            print(df2)
            print(df3)
            #储存eLSA
            way = (r'D:\python\financial engineer\AAA_database\data\btc_okx\eliteL'
                   r'SAccountRatio\{}'.format(bar))
            try:
                os.makedirs(way)
            except:
                pass
            df1.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')
            #储存eLSOI
            way = (r'D:\python\financial engineer\AAA_database\data\btc_okx\elit'
                   r'eLSOIRatio\{}'.format(bar))
            try:
                os.makedirs(way)
            except:
                pass
            df2.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')
            # 储存SA
            way = (r'D:\python\financial engineer\AAA_database\data\btc_okx\L'
                   r'SAccountRatio\{}'.format(bar))
            try:
                os.makedirs(way)
            except:
                pass
            df3.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    # get_one_eliteLSAccountRatio('OKB-USDT-SWAP', '4h')
    # print(get_one_eliteLSOIRatio('1INCH-USDT-SWAP', '1d'))
    # get_one_LSAccountRatio('SOL-USDT-SWAP','1d')
    # get_all_swap_name()
    get_all(['4h','1d']) #'1d', '4h', '1h'
