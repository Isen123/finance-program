import pandas as pd
from Api_Basic_Okex.Spider_contract import spider_contract
import matplotlib.pyplot as plt
from datetime import datetime
import matplotlib.dates as mdates
import os

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 30)


def analyze(object_message):
    """"""
    '''变量设置'''
    short_object = object_message[0]
    long_object = object_message[1]
    time_granularity = object_message[2]
    starttime = '20200101'
    # endtime = ''
    '''获取数据'''
    df = spider_contract(short_object, time_granularity, starttime=starttime)
    df_long = spider_contract(long_object, time_granularity, starttime=starttime)
    print(df)
    print(df_long)

    '''数据处理'''
    df_last_time = df.iloc[-1]['time']
    dflong_last_time = df_long.iloc[-1]['time']
    print(df_last_time)
    print(dflong_last_time)
    # 若df比df_long长度不一致的处理
    if df.shape[0] > df_long.shape[0]:
        df = df.tail(df_long.shape[0])
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx', index=False)
    df = pd.read_csv(r'/financial engineer/OKEx/dfx')
    if df_long.shape[0] > df.shape[0]:
        df_long = df_long.tail(df.shape[0])
    df_long.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx', index=False)
    df_long = pd.read_csv(r'/financial engineer/OKEx/dfx')


    # 若df先刷新，则dflong整体上移一行
    if df_last_time > dflong_last_time:
        df['long_time'] = df_long['time'].shift(-1)
        df['long_close'] = df_long['close'].shift(-1)
    # 若dflong先刷新，则df整体上移一行
    elif df_last_time < dflong_last_time:
        df['long_time'] = df_long['time'].shift(1)
        df['long_close'] = df_long['close'].shift(1)
    else:
        df['long_time'] = df_long['time']
        df['long_close'] = df_long['close']

    # 将跨品种套利的初始价差归零
    expensive_coin_name = short_object.split('-', maxsplit=2)[0]
    cheap_coin_name = long_object.split('-', maxsplit=2)[0]
    if expensive_coin_name != cheap_coin_name:
        coin_mult = df.iloc[0]['close'] / df.iloc[0]['long_close']
        df['long_close'] = df['long_close'] * coin_mult
    df['premium_rate'] = (df['long_close'] - df['close']) / df['close']
    # 去除空值行
    # df = df.dropna(axis=0, how='any')

    # 计算开始与结束时间
    start_time = df.iloc[0]['time']
    end_time = df.iloc[-1]['time']
    try:
        test_delta = datetime.strptime(end_time, '%Y-%m-%d %H:%M:%S')
    except:
        end_time = '{} 00:00:00'.format(str(end_time))
    # 将dates改成日期格式
    dates = list(df['time'])
    try:
        dates = [datetime.strptime(i, '%Y-%m-%d %H:%M:%S') for i in dates]
    except:
        new_dates = []
        for i in dates:
            i = '{} 00:00:00'.format(i)
            new_dates.append(i)
        dates = [datetime.strptime(i, '%Y-%m-%d %H:%M:%S') for i in new_dates]

    '''画图'''
    fig, ax = plt.subplots(nrows=2, ncols=1, sharex='all', figsize=(20, 10), dpi=90)  # 'all', 'row', 'col', 'none'
    locator = mdates.AutoDateLocator(minticks=20, maxticks=70)
    formatter = mdates.ConciseDateFormatter(locator)
    fig.suptitle('{}~~{}\n{}~~{}\n{}min'.format(short_object, long_object, start_time, end_time, time_granularity / 60))
    # 主图
    ax[0].plot(dates, df['premium_rate'], c='black')
    ax[0].grid()  # 网格线
    # 加竖线
    for index, row in df.iterrows():
        if str(row['time'])[-8:] == '00:00:00':
            day = str(row['time'])[:10]
            week = datetime.strptime(day, "%Y-%m-%d").weekday() + 1
            if week == 5:
                ax[0].axvline(row['time'], color='red')
    # 副图
    ax[1].plot(dates, df['close'], c='black')
    ax[1].plot(dates, df['long_close'], c='red')
    ax[1].xaxis.set_major_locator(locator)
    ax[1].xaxis.set_major_formatter(formatter)
    plt.xticks(rotation=60)
    ax[1].grid()  # 网格线
    # 加竖线
    for index, row in df.iterrows():
        if str(row['time'])[-8:] == '00:00:00':
            day = str(row['time'])[:10]
            week = datetime.strptime(day, "%Y-%m-%d").weekday() + 1
            if week == 5:
                ax[1].axvline(row['time'], color='red')
    '''进一步处理与'''
    # 判断周几
    day = str(end_time[:10])
    weekday = datetime.strptime(day, "%Y-%m-%d").weekday() + 1
    # 判断第几周
    year = int(end_time[:4])
    month = int(end_time[5:7])
    today = int(end_time[8:10])
    hour = int(end_time[11:13])

    num1 = int(datetime(year, month, today).strftime("%W"))
    num2 = int(datetime(year, month, 1).strftime("%W"))
    if weekday > 5:
        btc_week = num1 - num2 + 2
    elif weekday == 5 and hour >= 12:
        btc_week = num1 - num2 + 2
    else:
        btc_week = num1 - num2 + 1
    '''保存'''
    dir_path = r'C:\Users\17720\Desktop\premiu_rate\{}th month\{}th week\{}min'.format(
        month, btc_week, int(time_granularity / 60))
    folder = os.path.exists(dir_path)
    if not folder:  # 判断是否存在文件夹如果不存在则创建为文件夹
        os.makedirs(dir_path)
    plt.savefig(r'C:\Users\17720\Desktop\premiu_rate\{}th month\{}th week\{}min\{}=={}.jpg'.format(
        month, btc_week, int(time_granularity / 60), short_object, long_object))
    # plt.show()


if __name__ == '__main__':
    # for granularity in [3600 * 6]:
    #     for day in ['0416', '0423', '0625']:
    #         for coin in ['ETH']:
    #             for ccy in ['USDT', 'USD']:
    #                 object_message = ['{}-{}-SWAP'.format(coin, ccy),
    #                                   '{}-{}-21{}'.format(coin, ccy, day), granularity]
    #                 analyze(object_message)
    #                 print('{}-{}-21{}'.format(coin, ccy, day))

    # from future_future_Arbitrage.get_usdt_future_objects import get_usdt_future_object
    # future_object = get_usdt_future_object()
    # for coin in future_object:
    #     object_message = ['{}-210924'.format(coin), '{}-211231'.format(coin), 3600*6]
    #     analyze(object_message)

    # from future_future_Arbitrage.get_usdt_future_objects import get_usdt_future_object
    # future_object = get_usdt_future_object()
    # for coin in future_object:
    #     for object_message in [['{}-211015'.format(coin), '{}-211022'.format(coin), 3600*6],
    #                            ['{}-211022'.format(coin), '{}-211231'.format(coin), 3600*6],
    #                            ['{}-211231'.format(coin), '{}-220325'.format(coin), 3600*6],
    #                            ['{}-220325'.format(coin), '{}-211015'.format(coin), 3600*6]]:
    #         analyze(object_message)

    # 获取四个期限的现货-期货差价率图
    # coin = 'BTC-USDT'
    # for object_message in [['{}-SWAP'.format(coin), '{}-211022'.format(coin), 3600 * 6],
    #                        ['{}-SWAP'.format(coin), '{}-211029'.format(coin), 3600 * 6],
    #                        ['{}-SWAP'.format(coin), '{}-211231'.format(coin), 3600 * 6],
    #                        ['{}-SWAP'.format(coin), '{}-220325'.format(coin), 3600 * 6]]:
    #     analyze(object_message)

    object_message = ['BTC-USDT-SWAP', 'BTC-USDT-220325', 3600 * 12]
    analyze(object_message)
