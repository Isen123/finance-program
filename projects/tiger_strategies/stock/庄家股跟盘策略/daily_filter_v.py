import pandas as pd
import os

"""
筛选每日涨幅高的当中涨速快的
"""


pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
x = [8, 9, 10, 11, 12]
number = [10, 30]
now_day = str(pd.datetime.now()).split()[0]


# now_day = '2019-10-29'


def filter_small_v(filter_x, filter_number):
    global bt, at
    os.mkdir(r'C:\Users\17720\Desktop\Python\xbx'
             r'_stock\America\{}\{}_x{}_n{}W_last'.format(now_day, now_day, filter_x, filter_number))
    for root, dirs, files in os.walk(r'C:\Users\17720\Desktop\Python\xbx_stock\Americ'
                                     r'a\{}\{}_x{}_n{}W'.format(now_day, now_day, filter_x, filter_number)):
        for file in files:
            df = pd.read_csv(
                r'C:\Users\17720\Desktop\Python\xbx_st'
                r'ock\America\{}\{}_x{}_n{}W\{}'.format(now_day, now_day, filter_x, filter_number, file),
                parse_dates=['时间']
            )
            for index, row in df.iterrows():
                if row["当前对低涨幅"] > 1.03:
                    at = row['时间']
                    break
            for index, row in df.iterrows():
                if row["当前对低涨幅"] > 1.08:
                    bt = row['时间']
                    break
            df1 = df[df['时间'] <= bt]
            a = df1['量'].value_counts()
            a = dict(a)
            if 0 not in a.keys():
                a[0] = 0
            change_m = (bt - at).seconds / 60
            change_v = 5 / (change_m + 0.01)
            if change_v > 0.15 and change_v < 400 and a[0] < 10:
                df.to_csv(r'C:\Users\17720\Desktop\Python\xbx_stock\Americ'
                          r'a\{}\{}_x{}_n{}W_last\{}'.format(now_day, now_day, filter_x, filter_number, file))
                print('{} add to last {}'.format(file, change_v))
            else:
                print('{} out to last {}'.format(file, change_v))


for filter_x in x:
    for filter_number in number:
        filter_small_v(filter_x, filter_number)
