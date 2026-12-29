from urllib.request import urlopen
import pandas as pd
import time
import datetime

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 300)

"""
排除条件：
2.近5个交易日不存在涨幅振幅大于10%的交易日，五个交易日内累计价差不超过15%（量化）
2.不存在明显突破（可用增长率衡量）（预备量化）
3.40w对4，10w对7.5，5w对10（10w以下为异动）（预备量化）
3.最近成交量不少于500（预备量化）
5.股价低于一元（量化）

注：
2.降准适用所有标的
2.延期成交适用于所有标的
3.周四以及周五触发邻末降准

买入期权：
2.尽量虚值
2.尽量价位0.2附近，最好0.2+
"""


def single_analys(objection, goal_day):
    global url, df, gaol_index,df5,gap_day,gap_day4
    now_day = str(pd.datetime.now()).split()[0]
    year, month, day = str(goal_day[0:4]), str(goal_day[4:6]), str(goal_day[6:8])
    goal_day = '{}-{}-{}'.format(year, month, day)
    start = time.mktime(time.strptime(goal_day, '%Y-%m-%d'))
    end = time.mktime(time.strptime(now_day, '%Y-%m-%d'))
    count_days = int((end - start) / (24 * 60 * 60)) + 15
    # 计算目标日期与今日地距离

    # # 爬取数据
    i = 5
    success = 'f'
    # print('爬取单日数据...')
    while True:
        try:
            url = r'https://push2his.eastmoney.com/api/qt/stock/kline/get?secid=10{}.{}' \
                  r'&fields1=f1%2Cf2%2Cf3%2Cf4%2Cf5&fields2=f51%2Cf52%2Cf53%2Cf54%2Cf' \
                  r'55%2Cf56%2Cf57%2Cf58%2Cf59%2Cf60%2Cf61&lmt={}&klt=101&fqt=2&end=30000101' \
                  r'&ut=YOUR_UT&' \
                  r'cb=cb_1648800868005_10432698'.format(i, objection, count_days)
            data = urlopen(url).read().decode('utf-8')
            data = data.split(':', maxsplit=20)[-1]
            data = data.rstrip('}});')
            df = eval(data)
            success = 't'
        except:
            i += 1
        if success == 't':
            break
    m = ['f1', 'f2', 'f3', 'f4', 'f5']
    da = []
    for stock in df:
        da.append(dict(zip(m, stock.split(','))))
    df = pd.DataFrame(da)
    df.rename(columns={'f1': 'time', 'f2': 'open', 'f3': 'close',
                       'f4': 'high', 'f5': 'low'}, inplace=True)
    df.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\dfx', index=False)
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\dfx')
    # 计算五日内的单日涨幅与振幅是否合格
    df['yest_close'] = df['close'].shift(1)
    df['increase'] = abs((df['high'] - df['yest_close']) / df['yest_close'])
    df['swing'] = (df['high'] - df['low']) / df['low']
    goal_day = datetime.datetime.strptime(goal_day, '%Y-%m-%d')
    i = 1
    suc = 0

    while True:
        try:
            # print('计算目标日...')
            last_day = goal_day - datetime.timedelta(days=i)
            gaol_index = int(df[df['time'] == str(last_day)[0:10]].index.tolist()[0])
            suc = 1
        except:
            i += 1
        if suc == 1:
            break
    # 确定不同长度的片段
    df5 = df.iloc[gaol_index - 4:gaol_index + 1]
    df5 = df5.reset_index(inplace=False, drop=True)
    df3 = df5.iloc[-3:]
    df4 = df5.iloc[-4:]
    df3 = df3.reset_index(inplace=False, drop=True)
    # 计算5内最大单日
    single_increase = df5['increase'].max()
    single_swing = df5['swing'].max()
    one_day_mount = max(single_swing, single_increase)
    try:
        single_dayday = int(df5[df5['increase'] == one_day_mount].index.tolist()[0])
    except:
        single_dayday = int(df5[df5['swing'] == one_day_mount].index.tolist()[0])
    gap_day = 5 - single_dayday
    one_day_mount = round(one_day_mount, 3)

    # 计算4内最大单日
    single_increase = df4['increase'].max()
    single_swing = df4['swing'].max()
    one_day_mount4 = max(single_swing, single_increase)
    try:
        single_dayday4 = int(df4[df4['increase'] == one_day_mount4].index.tolist()[0])
    except:
        single_dayday4 = int(df4[df4['swing'] == one_day_mount4].index.tolist()[0])
    gap_day4 = 4 - single_dayday4
    one_day_mount4 = round(one_day_mount4, 3)

    # 计算5日
    min_price = round(df5['low'].min(), 3)
    df5_index = int(df5[df5['low'] == min_price].index.tolist()[0])
    df5 = df5.iloc[df5_index:]
    max_price = round(df5['high'].max(), 3)
    five_days_mount = round((max_price - min_price) / min_price, 3)

    # 计算3日
    min_price = round(df3['low'].min(), 3)
    df3_index = int(df3[df3['low'] == min_price].index.tolist()[0])
    df3 = df3.iloc[df3_index:]
    max_price = round(df3['high'].max(), 3)
    three_days_mount = round((max_price - min_price) / min_price, 3)
    # 5内最大单日，4内最大单日，五日累计，三日累计
    return one_day_mount, one_day_mount4, five_days_mount, three_days_mount


if __name__ == '__main__':
    print(df5)
    one_day_mount, one_day_mount4, five_days_mount, three_days_mount=single_analys('CCJ', '20220316')
    print('5内最大单日：', one_day_mount,end='  ')
    if one_day_mount >= 0.1:
        print('前{}日幅度过大，注意'.format(gap_day))
    else:
        print('')
    print('4内最大单日：', one_day_mount4,end='  ')
    if one_day_mount4 >= 0.1:
        print('前{}日幅度过大，排除！！！！！'.format(gap_day4))
    else:
        print('')
    print('三日幅度：', three_days_mount,end='  ')
    if three_days_mount >= 0.15:
        print('三日幅度疑似，注意')
    else:
        print('')
    print('五日幅度：', five_days_mount,end='  ')
    if five_days_mount >= 0.15:
        print('五日幅度疑似，注意')
    else:
        print('')
    stock_price = df5.iloc[-1]['close']
    if stock_price < 1:
        print('股价过低，排除！！！！！')