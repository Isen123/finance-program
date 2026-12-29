import pandas as pd
import urllib3
import os
import requests
import json
import time
import urllib.request

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)

"""
爬取okx的永续合约和现货k线
"""


def get_one_kline_part(name, endT, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.okx.com/priapi/v5/market/history-candles?instId={}&'
                   r'after={}000&bar={}&limit=480000'.format(name, endT, big_bar))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            msg = data['msg']
            data = data['data']
            if msg == "Instrument ID doesn't exist." or not data:
                df = pd.DataFrame()
            else:
                df = pd.DataFrame(data)
                # print(df)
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
                # print(df)
                df = df.reindex(index=df.index[::-1])
                df.reset_index(inplace=True, drop=True)
                df.rename(columns={1: 'open', 2: 'high', 3: 'low', 4: 'close', 5: 'volume', 7: 'amount'}, inplace=True)
                del df[8], df[6]
                print('get {} {} {}——{}'.format(name, bar, df.iloc[0]['time'], df.iloc[-1]['time']))
            # print(df, msg)
            return df, msg
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry kline................................')


def get_one_kline(name, bar):
    spider_fragment_num = -1
    df = pd.DataFrame()
    endT = 3000000000
    while True:
        spider_fragment_num += 1
        df_part, msg = get_one_kline_part(name, endT, bar)
        if df_part.empty:
            break
        df_part_open = df_part.loc[0, 'time']
        endT = time.strptime(df_part_open, "%Y-%m-%d %H:%M:%S")
        endT = int(time.mktime(endT))
        df = df_part._append(df, ignore_index=True)
    # print(df)
    # print('msg:{}'.format(msg))
    return df, msg


def get_all_swap_name(save_json=None, verbose=True):
    while True:
        try:
            """返回 (全部列表, TradFi列表, 非TradFi列表)，元素为合约名称 instId。"""
            url = "https://www.okx.com/api/v5/public/instruments?instType=SWAP"
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                              "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
                "Accept": "application/json",
                "Referer": "https://www.okx.com/zh-hans/markets/futures-swap/usdt-all",
            }

            data = []
            for i in range(3):
                try:
                    req = urllib.request.Request(url, headers=headers)
                    with urllib.request.urlopen(req, timeout=15) as r:
                        data = json.loads(r.read().decode("utf-8")).get("data") or []
                    if data:
                        break
                except Exception:
                    if i < 2:
                        time.sleep(2 * (i + 1))
            if not data:
                raise RuntimeError("OKX 接口返回为空")

            #过滤公司股票
            swaps = [x for x in data if x.get("instId", "").endswith("-USDT-SWAP")]
            all_contracts = sorted(x["instId"] for x in swaps)          # 只排序 1 次
            tradfi_set = {x["instId"] for x in swaps if x.get("instCategory") in ("3", "4")}
            tradfi_contracts = [x for x in all_contracts if x in tradfi_set]
            non_tradfi_contracts = [x for x in all_contracts if x not in tradfi_set]
            return all_contracts, tradfi_contracts, non_tradfi_contracts
        except:
            time.sleep(1)
            # 打印错误
            # traceback.print_exc()
            print('retry get_all_swap_name................................')


def get_all_swap(bar_list):
    clean_swap_list = get_all_swap_name()[2]
    print(clean_swap_list)
    not_exist_list = []
    for bar in bar_list:
        for num in range(0, len(clean_swap_list)):
            print('{}/{}爬取{} {}：'.format(num + 1, len(clean_swap_list), clean_swap_list[num], bar))
            df, msg = get_one_kline(clean_swap_list[num], bar)
            print(df)
            if msg == "Instrument ID doesn't exist.":
                not_exist_list.append(clean_swap_list[num])
            else:
                way = (r'D:\python\financial engineer\AAA_dat'
                       r'abase\data\btc_okx\swap\all_swap\{}'.format(bar))
                try:
                    os.makedirs(way)
                except:
                    pass
                df.to_csv(r'{}\{}'.format(way, clean_swap_list[num]), index=False, encoding='utf-8-sig')
            print('not_exist_list:{}'.format(not_exist_list))


if __name__ == '__main__':
    # print(get_all_swap_name())
    # print(get_one_kline_part('BTC-USDT-SWAP', 1724947200, '1d'))
    # print(get_one_kline('AAVE-USDT-SWAP', '1d'))
    get_all_swap(['1d', '4h'])  #'1d', '4h', '1h'
