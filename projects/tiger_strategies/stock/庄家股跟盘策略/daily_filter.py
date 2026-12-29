from urllib.request import urlopen
import pandas as pd
import os

"""
筛选每日涨幅高的
"""

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
now_day = str(pd.datetime.now()).split()[0]
# now_day='2019-10-26'
increase_list = [8, 9, 10, 11, 12]
number = [100000, 300000]


def get_df():
    """x10中包括对开10及对低15"""
    pd.set_option('expand_frame_repr', False)
    pd.set_option('display.max_rows', 50)
    page = 1
    df = pd.DataFrame()
    while page < 20:
        url = r'http://43.push2.eastmoney.com/api/qt/clist/get?cb=jQuery1124015464488855666514_1571227263480&pn={}' \
              r'&pz=20&po=2&np=2&ut=YOUR_UT&fltt=2&invt=2&fid=f3&fs=m:105,m:106,' \
              r'm:107&fields=f1,f2,f3,f4,f5,f6,f7,f8,f9,f10,f12,f13,f14,f15,f16,f17,f18,f20,f21,f23,f24,' \
              r'f25,f26,f22,f33,f11,f62,f128,f136,f115,f152&_=1571227263482'.format(page)
        content = urlopen(url).read().decode('utf-8')
        content = content.split(':', maxsplit=8)[-1]
        content = content.rstrip('}});')
        df = df.append(pd.DataFrame(eval(content)))
        page += 1
    print('成功遍历抓取基本df')
    df = df[['f12', 'f14', 'f17', 'f15', 'f2', 'f16', 'f18', 'f7', 'f3']]
    df.rename(columns={'f12': '代码', 'f14': '名称', 'f17': '开', 'f15': '高', 'f2': '收',
                       'f16': '低', 'f18': '昨收', 'f7': '振幅', 'f3': '涨幅', }, inplace=True)
    df['对低涨幅'] = (df['高'] / df['低'] - 1) * 100
    df['对开涨幅'] = (df['高'] / df['开'] - 1) * 100
    df = df[df['开'] > 0.25]
    print('成功过滤开盘价小于0.25美元的股票')

    os.mkdir(r'C:\Users\17720\Desktop\Python\America_strategy\America\{}'.format(now_day))
    for i1 in increase_list:
        df = df[df['对低涨幅'] > i1]
        df = df.append(df[df['对开涨幅'] > i1])
        df.drop_duplicates(["代码"], keep="first", inplace=True)
        os.mkdir(r'C:\Users\17720\Desktop\Python\America_strategy\America\{}\{}_x={}'.format(now_day, now_day, i1))
        df.to_csv(r'C:\Users\17720\Desktop\Python\America_strategy\America\{}\{}_x{}'.format(now_day, now_day, i1),
                  index=False)


def circulate_get_one_minute_from_df():
    print('正在获取股票分钟数据')
    for i in increase_list:
        df_data = pd.read_csv(
            r'C:\Users\17720\Desktop\Python\America_strategy\America\{}\{}_x{}'.format(now_day, now_day, i)
        )
        dm = df_data['代码']
        dm = list(dm)
        for gpdm in dm:
            get_one_minute_from_df(gpdm, i)


def get_one_minute_from_df(gpdm, i):
    url = r'http://93.push2his.eastmoney.com/api/qt/stock/trends2/get?fields1=f1,f2,f3,f4,' \
          r'f5,f6,f7,f8,f9,f10,f11,f12,f13&fields2=f51,f52,f53,f54,f55,f56,f57,f58&ut' \
          r'=YOUR_ID&iscr=0&ndays=2&secid=105.{}' \
          r'&cb=jQuery18303271434033386189_1571291808250&_=1571291808559'.format(gpdm)
    minute_data = []
    data = urlopen(url).read().decode('utf-8')
    if 'null' in data:
        url_1 = r'http://93.push2his.eastmoney.com/api/qt/stock/trends2/get?fields1=f1,f2,f3,f4,' \
                r'f5,f6,f7,f8,f9,f10,f11,f12,f13&fields2=f51,f52,f53,f54,f55,f56,f57,f58&ut' \
                r'=YOUR_ID&iscr=0&ndays=2&secid=107.{}' \
                r'&cb=jQuery18303271434033386189_1571291808250&_=1571291808559'.format(gpdm)
        data = urlopen(url_1).read().decode('utf-8')
    if 'null' in data:
        url_1 = r'http://93.push2his.eastmoney.com/api/qt/stock/trends2/get?fields1=f1,f2,f3,f4,' \
                r'f5,f6,f7,f8,f9,f10,f11,f12,f13&fields2=f51,f52,f53,f54,f55,f56,f57,f58&ut' \
                r'=YOUR_ID&iscr=0&ndays=2&secid=106.{}' \
                r'&cb=jQuery18303271434033386189_1571291808250&_=1571291808559'.format(gpdm)
        data = urlopen(url_1).read().decode('utf-8')
    data = data.split(':', maxsplit=20)[-1]
    data = data.rstrip('}});')
    df = eval(data)
    m = ['f1', 'f2', 'f3', 'f4', 'f5', 'f6', 'f7', 'f8']
    for stock in df:
        minute_data.append(dict(zip(m, stock.split(','))))
    minute_data = pd.DataFrame(minute_data)
    minute_data.rename(columns={'f1': '时间', 'f2': '开', 'f3': '收', 'f4': '高', 'f5': '低', }, inplace=True)
    minute_data['代码'] = gpdm
    print('grasp {} minute new_coin_1h into {} successfully......'.format(gpdm, i))
    minute_data.to_csv(
        r'C:\Users\17720\Desktop\Python\America_strategy\America\{}\{}_x={}\{}--{}'.format(now_day, now_day, i, now_day,
                                                                                           gpdm))


def filter_small_volume(stock, number1, i):
    """x1是1.1与1.15，i是10与15"""
    df = pd.read_csv(
        r'C:\Users\17720\Desktop\Pyth'
        r'on\xbx_stock\America\{}\{}_x={}\{}--{}'.format(now_day, now_day, i, now_day, stock),
    )
    today1 = df['开'][0]
    df['当前对开涨幅'] = df['高'] / today1
    df['当前对低涨幅'] = df['高'] / df['低'].expanding().min()
    df['累量'] = df['f6'].cumsum()
    df['累额'] = df['f7'].cumsum()
    df.rename(columns={'f6': '量', 'f7': '额'}, inplace=True)
    df = df[['代码', '时间', '开', '收', '高', '低', '量', '额', '累量', '累额', '当前对开涨幅', '当前对低涨幅']]
    for index, row in df.iterrows():
        if row["当前对低涨幅"] > 1.07:
            if row["累额"] < number1:
                print('{}_{} out {}...'.format(i, number1, stock))
            else:
                print('{}_{} add {}...'.format(i, number1, stock))
                df.to_csv(r'C:\Users\17720\Desktop\Python\xbx_stock\Ame'
                          r'rica\{}\{}_x{}_n{}\{}'.format(now_day, now_day, i, '{}W'.format(int(number1 / 10000)),
                                                          stock))
            break


def circulate_filter_small_volume():
    print('正在过滤相对涨幅超过x%时累计交易额小y万的股票')

    for i in increase_list:
        for z in number:
            os.mkdir(r'C:\Users\17720\Desktop\Python\xbx'
                     r'_stock\America\{}\{}_x{}_n{}'.format(now_day, now_day, i, '{}W'.format(int(z / 10000))))
            df2 = pd.read_csv(
                r'C:\Users\17720\Desktop\Python\America_strategy\America\{}\{}_x{}'.format(now_day, now_day, i),
            )
            for y in df2['代码']:
                filter_small_volume(y, z, i)


get_df()
circulate_get_one_minute_from_df()
circulate_filter_small_volume()
