import pandas as pd
import urllib3
import os
import requests
import time
import traceback

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def get_coin_ID_message(coin_address):
    while True:
        try:
            # 获取coin爬虫前置信息
            headers = {
                'User-Agent': 'Mozilla/5.0',
            }
            message_url = (r'https://api.coinmarketcap.com/dexer/v3/dexer/search/main-site?'
                           r'keyword={}&all=false'.format(coin_address))
            message = requests.get(message_url, headers=headers, verify=False).json()
            message = message['data']['pairs']
            df_message = pd.DataFrame(message)
            # print(df_message)
            return df_message
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry message********************************************************************'
                  '***************************************************************************'
                  '*****************************************************')


def get_one_coin_part(platformId, poolId, endT):
    headers = {
        'User-Agent': 'Mozilla/5.0',
    }
    while True:
        try:
            # 获取coin方案一
            url = (r'https://api.coinmarketcap.com/kline/v3/k-line/candles/{}/{}?reverse-order=false&'
                   r'usd=true&pm=p&type=1m&to={}000&countBack=100000'.format(platformId, poolId, endT))
            data = requests.get(url, headers=headers, verify=False).json()
            data = data['data']
            df = pd.DataFrame(data)
            # print(data)
            if df.empty:
                # print('df为空......获取结束......')
                break
            # 获取coin方案二
            if df.loc[0, 'close'] > 100:
                url = (r'https://api.coinmarketcap.com/kline/v3/k-line/candles/{}/{}?reverse-order=true&'
                       r'usd=true&pm=p&type=1m&to={}000&countBack=10000'.format(platformId, poolId, endT))
                data = requests.get(url, headers=headers, verify=False).json()
                data = data['data']
                df = pd.DataFrame(data)
                if df.empty:
                    # print('df为空......获取结束......')
                    break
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
            # 删除无关变量
            del df['strTime']
            break
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry coin_part********************************************************************'
                  '**************************************************************************')
    # print(df)
    return df


def get_one_coin(coin_address):
    df_message = get_coin_ID_message(coin_address)
    for index, row in df_message.iterrows():
        spider_fragment_num = -1
        df = pd.DataFrame()
        endT = 3000000000
        platformId = row['platformId']
        poolId = row['poolId']
        coin_name = row['baseTokenSymbol']
        # print(platformId,poolId,endT)
        while True:
            spider_fragment_num += 1
            df_part = get_one_coin_part(platformId, poolId, endT)
            # print(df_part)
            if df_part.empty:
                break
            df_part_open = df_part.loc[0, 'time']
            endT = time.strptime(df_part_open, "%Y-%m-%d %H:%M:%S")
            endT = int(time.mktime(endT))
            # print(df_part)
            # print(len(df_part))
            # print(df_part_open)
            df = df_part._append(df, ignore_index=True)
        df['cum vol'] = df['volume'].cumsum()
        # print(df)
        if df.loc[len(df) - 1, 'cum vol'] > 10000:
            print('{}-{}交易量{} 合格！ 片段={}'.format(platformId, poolId, int(df.loc[len(df) - 1, 'cum vol']),
                                                       spider_fragment_num))
            df['name'] = coin_name
            df['address'] = coin_address
            # print(df)
            return df
        else:
            print('{}-{}交易量{} 不合格！ 片段={}'.format(platformId, poolId, int(df.loc[len(df) - 1, 'cum vol']),
                                                         spider_fragment_num))


def get_all_coin_on_list(banker_code):
    df_coin_address = pd.read_csv(r'D:\python\financial engineer\BTC\golden_dog_stra'
                                  r'tigies\banker_follow_strategy\data\list_data\{}'.format(banker_code))
    print('要获取的全部coin token：')
    print(df_coin_address)
    trap_list = []
    for index, row in df_coin_address.iterrows():
        name = row['name']
        profit = row['profit']
        # print(profit)
        print('获取{}/{}号 {} {} ......:'.format(index, len(df_coin_address) - 1, name, row['address']))
        df = get_one_coin(row['address'])
        if df is not None:
            df['profit'] = profit
            print(df)
            # 储存
            way = (r'D:\python\financial engineer\BTC\golden_dog_stratigies\banker_follo'
                   r'w_strategy\data\banker_1m\{}'.format(banker_code))
            try:
                os.makedirs(way)
            except:
                pass
            df.to_csv(r'{}\{}'.format(way, row['address']), index=False, encoding='utf-8-sig')
        else:
            trap_list.append(row['address'])
            print('df为空，疑似买入陷进！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！'
                  '！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！\n！！！！'
                  '！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！'
                  '！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！！\n')
    print('假币：')
    print(trap_list)


if __name__ == '__main__':
    # print(get_one_coin_part(16,16043358, 3000000000))
    # print(get_one_coin('CEMirYrasPgVRi9JPabBaj6tr7JNT9vjvF62fN5jrGy1'))
    get_all_coin_on_list('banker2')
