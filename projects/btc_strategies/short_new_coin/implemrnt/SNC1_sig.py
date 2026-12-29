import os
import pandas as pd
import urllib3
import requests
import time
from dateutil.relativedelta import relativedelta
import traceback


urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
1.计算当日按SNC1适合做空的swap列表
2.计算当日若做空应该平仓的swap列表
'''

def get_new_swap_name(num,Authorization):
    while True:
        try:
            url = r'https://www.okx.com/priapi/v5/public/simpleProduct?instType=SWAP&includeType=1'
            headers = {'Authorization':Authorization}
            data = requests.get(url, headers=headers, verify=False).json()
            # print(data)
            data = data['data']
            df = pd.DataFrame(data)
            df = df.sort_values(by='listTime', ascending=True)
            for index, row in df.iterrows():
                if row['instId'].split('-')[1] != 'USDT':
                    df = df.drop(index=index)
            df=df.iloc[-num:]
            # print(df)
            return list(df['instId'])
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry get_new_swap_name................................')


def get_one_kline(name, endT, bar):
    while True:
        try:
            big_bar = bar.upper()
            url = (r'https://www.okx.com/priapi/v5/market/candles?instId={}&'
                   r'before={}&bar={}&limit=50'.format(name, endT, big_bar))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            msg = data['msg']
            data = data['data']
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
            # print('get {} {} {}——{}'.format(name, bar, df.iloc[0]['time'], df.iloc[-1]['time']))
            # print(df, msg)
            return df, msg
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry get_one_kline................................')


def get_one_new_funding(name):
    while True:
        try:
            url = (r'https://www.okx.com/priapi/v5/public/funding-rate?'
                   r'instId={}'.format(name))
            data = requests.get(url, verify=False,
                                # headers=headers,
                                # proxies=proxies
                                timeout=3
                                ).json()
            # print(data)
            fundingRate = data['data'][0]['fundingRate']
            # print(fundingRate)
            return eval(fundingRate)
        except:
            time.sleep(1)
            #打印错误
            # traceback.print_exc()
            print('retry get_one_new_funding................................')


def analyse_one_swap(name):
    df_pre=pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_new'
                       r'_coin\implemrnt\pre_trade')
    # print(df_pre)
    preNameList=list(df_pre['name'])
    df=get_one_kline(name,3000000000,'1d')[0]
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_n'
              r'ew_coin\implemrnt\test',index=False)
    df=pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\BTC\exchange_strategy\short_n'
              r'ew_coin\implemrnt\test')
    # 去除首日或盘前
    df['change'] = df['close'] / df['close'].shift(1)
    if name in preNameList:
        preEndT=df_pre[df_pre['name'] == name]['preEndT'].iloc[0]
        df = df[df['time'] > preEndT]
        # print(preEndT)
    else:
        df.dropna(inplace=True)
        df.reset_index(inplace=True, drop=True)
    # print(df)
    dfResult=pd.DataFrame()
    dfResult.loc[0, 'name'] = name
    dfResult.loc[0, 'shortT'] = dfResult.loc[0,'stopShortT']=pd.to_datetime('2199-01-01 00:00:00')
    dfResult.loc[0, 'lastFund'] = get_one_new_funding(name)
    try:
        dfResult.loc[0, 'newP'] = df.iloc[-1]['close']
        dfResult.loc[0, 'newR'] = '{}%'.format(round((df.iloc[-1]['change']-1)*100,2))
    except:
        pass
    for index, row in df.iterrows():
        if row['change']<1:
            goalShortDay=row['time']
            goalShortDay=pd.to_datetime(goalShortDay)
            goalShortDay=goalShortDay+relativedelta(days=1)
            dfResult.loc[0,'shortT']=goalShortDay
            dfResult.loc[0,'stopShortT']=goalShortDay+relativedelta(days=1)
            dfResult.loc[0, 'goalDayAmt'] = row['amount']
            break
    # print(goalShortDay)
    # print(dfResult)
    return dfResult


def analyse_all_swap(num,Authorization,addMonitorList_std):
    swap_list=get_new_swap_name(num,Authorization)
    swap_list=addMonitorList_std+swap_list
    # print(swap_list)
    df=pd.DataFrame()
    for swap in swap_list:
        df1=analyse_one_swap(swap)
        df = pd.concat([df, df1], ignore_index=True)
    # df = df.sort_values(by='shortT', ascending=True)
    # df=df[::-1]
    df.reset_index(inplace=True, drop=True)
    # print(df)
    return df



if __name__ == '__main__':
    Authorization=os.getenv("API_AUTHORIZATION", "")
    addMonitorList_std=['XPL-USDT-SWAP']
    # get_new_swap_name(3,Authorization)
    # get_one_new_funding('0G-USDT-SWAP')
    analyse_one_swap('YB-USDT-SWAP')
    # print(analyse_all_swap(3,Authorization,addMonitorList_std))
