import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import matplotlib.dates as mdates
import os
from spider_contract import spider_kline
from get_friday import delivery_time_recognizer, get_friday


def calculate(bar, stock1, stock2):
    # 获取两个股票行情
    df = spider_kline(bar, stock1)
    df_long = spider_kline(bar, stock2)
    # 将两个股票按时间索引进行横向拼接
    df = pd.merge(df, df_long, how='right', on='time')
    df = df.dropna(axis=0, how='any')
    df = df[['time', 'close_x', 'close_y']]
    df.rename(columns={'close_x': 'close',
                       'close_y': 'long_close',
                       }, inplace=True)
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\OKEx\dfx', index=False)
    df = pd.read_csv(r'/financial engineer/OKEx/dfx')

    # 初始价差归零
    coin_mult = df.iloc[-1]['close'] / df.iloc[-1]['long_close']
    df['long_close'] = df['long_close'] * coin_mult
    # 计算价差率
    df['premium_rate'] = (df['long_close'] - df['close']) / df['close']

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
    print(df)

    '''画图'''
    start_time = str(start_time)
    end_time = str(end_time)
    delivery_times = delivery_time_recognizer(start_time, end_time)
    friday_times = get_friday(start_time, end_time)
    fig, ax = plt.subplots(nrows=2, ncols=1, sharex='all', figsize=(20, 10), dpi=90)  # 'all', 'row', 'col', 'none'
    locator = mdates.AutoDateLocator(minticks=20, maxticks=70)
    formatter = mdates.ConciseDateFormatter(locator)
    fig.suptitle('{}~~{}\n{}'.format(stock1, stock2, bar))
    # 主图
    ax[0].plot(dates, df['premium_rate'], c='black')
    ax[0].grid(axis='y')  # 网格线
    # 主图加竖线
    for b in friday_times:
        ax[0].axvline(b, color='green')
    for a in delivery_times:
        ax[0].axvline(a, color='red')

    # 副图
    ax[1].plot(dates, df['close'], c='black')
    ax[1].plot(dates, df['long_close'], c='red')
    ax[1].xaxis.set_major_locator(locator)
    ax[1].xaxis.set_major_formatter(formatter)
    plt.xticks(rotation=60)
    ax[1].grid()  # 网格线
    # 副图加竖线
    for b in friday_times:
        ax[0].axvline(b, color='green')
    for a in delivery_times:
        ax[0].axvline(a, color='red')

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
    plt.legend([stock1, stock2])
    '''保存'''
    dir_path = r'C:\Users\17720\Desktop\premiu_rate\{}\{}th month\{}'.format(year, month, bar)
    folder = os.path.exists(dir_path)
    if not folder:  # 判断是否存在文件夹如果不存在则创建为文件夹
        os.makedirs(dir_path)
    plt.savefig(r'C:\Users\17720\Desktop\prem'
                r'iu_rate\{}\{}th month\{}\{}-{}'.format(year, month, bar, stock1, stock2))
    plt.show()


if __name__ == '__main__':
    calculate('1D', 'ETH-USDT', 'LTC-USDT')
