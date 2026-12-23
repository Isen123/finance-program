from urllib.request import urlopen
import pandas as pd
import time
import datetime
import urllib

# from datetime import datetime

'''
3月12日下午16点的时候当周进行交割，
交割后0312当周合约结束，
原来的次周0319变为当周0319，
原来的当季0326变为次周0326，
原来的次季0625变为当季0625，
生成一个新的次季0924

轮换律：
当周次周每周五轮换
当季次季每季倒数第三个周五轮换（此时当季变成次周）
周级(非季级转化)合约存在时间：两周
季级合约存续时间：上上季倒数第三个周五至结束季最后一个周五

升水律：
轮换后，远期K线对接上旧的近期K线，大幅升水，premium_rate飙升
'''


def spider_one_contract(objects, granularity, size=1000, starttime='20190101',
                        endtime=time.strftime("%Y%m%d%H%M%S", time.localtime())):
    """
    objects:交易标的
    granularity:时间粒度
    size：获取片段长度
    """
    # 现在时间
    now = int(time.time())
    now_timeArray = time.localtime(now)
    dt = time.strftime("%Y-%m-%d %H:%M:%S", now_timeArray)
    # dt2 = datetime.datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
    # dt2 = (dt2 + datetime.timedelta(seconds=3)).strftime("%Y-%m-%d %H:%M:%S")
    now_timeArray = time.strptime(dt, "%Y-%m-%d %H:%M:%S")
    now_timestamp = time.mktime(now_timeArray)

    # 数据收集
    host = 'https://www.okx.com'
    if objects[-4:] == 'SWAP':
        path = '/v2/perpetual/pc/public/instruments/{}/candles'.format(objects)
    elif objects[-4:] == 'USDT':
        path = '/v2/spot/instruments/{}/candles'.format(objects)
    else:
        path = '/v3/futures/pc/market/{}/candles'.format(objects)
    querys = 'granularity={}&size={}&t={}'.format(granularity, size, now_timestamp)
    url = host + path + '?' + querys
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebK'
                             'it/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36'}
    req = urllib.request.Request(url=url, headers=headers)
    data = urllib.request.urlopen(req).read()

    # 数据清洗
    data = str(data)
    data = data.split(':', maxsplit=2)[-1]
    # print(new_coin_1h)
    try:
        data = data.rstrip(""","detailMsg":"","error_code":"0","error_message":"","msg":"success"}'""")
        # print(new_coin_1h)
        df = eval(data)
    except:
        data = data.rstrip(""","detailMsg":"","error_code":"0","error_message":"","msg":"成功"}'""")
        # print(new_coin_1h)
        df = eval(data)
    df = pd.DataFrame(df)
    df.rename(columns={0: 'time', 1: 'open', 2: 'high',
                       3: 'low', 4: 'close', 5: 'vol'}, inplace=True)
    df = df[['time', 'open', 'high', 'low', 'close', 'vol']]
    for i in range(0, df.shape[0]):
        dt = str(df.loc[i, 'time'])[:-5].replace('T', ' ')
        startTime = datetime.datetime.strptime(dt, "%Y-%m-%d %H:%M:%S")
        startTime2 = (startTime + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M:%S")
        df.loc[i, 'time'] = startTime2
    df['time'] = df['time'].apply(lambda x: datetime.datetime.strptime(x, '%Y-%m-%d %H:%M:%S'))
    df = df[(df['time'] >= pd.to_datetime(starttime))]
    df = df[(df['time'] <= pd.to_datetime(endtime))]
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx',
              index=False)
    df = pd.read_csv(r'/financial engineer/OKEx/dfx')
    # print(objects)
    return df


def spider_contract(objects, granularity, size=1000, starttime='20190101',
                    endtime=time.strftime("%Y%m%d%H%M%S", time.localtime())):
    global quarter
    future_num = objects.split('-', 3)[-1]
    try:
        a = int(future_num)
        future_sig = 'yes'
    except:
        future_sig = 'no'
    if future_sig == 'no':
        result = spider_one_contract(objects, granularity, size=1000, starttime='20190101',
                                     endtime=time.strftime("%Y%m%d%H%M%S", time.localtime()))
        return result
    if future_sig == 'yes':
        main_result = spider_one_contract(objects, granularity, size=1000, starttime='20190101',
                                          endtime=time.strftime("%Y%m%d%H%M%S", time.localtime()))
        print(main_result)
        # 探测母样本最早时间，最近时间
        earliest_time = main_result.iloc[0]['time']
        earliest_time = datetime.datetime.strptime(earliest_time, '%Y-%m-%d %H:%M:%S')
        last_time = main_result.iloc[-1]['time']
        last_time = datetime.datetime.strptime(last_time, '%Y-%m-%d %H:%M:%S')
        # print(earliest_time, last_time)
        '''
        2.按母样本计算分段区间
        2.获取并分段所有样本
        3.排序并区分真片段与伪片段
        3.按顺序拼接真片段
        
        '''
        month = int(last_time.strftime('%m'))
        # print(month)
        # 获取全部样本





if __name__ == '__main__':
    a = spider_contract('BTC-USDT-SWAP', 3600 * 6)
