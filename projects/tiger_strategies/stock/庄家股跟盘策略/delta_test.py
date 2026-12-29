import pandas as pd
import os
import matplotlib.pyplot as plt

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
big = r'C:\Users\17720\Desktop\Python\xbx_stock\America\2019-10-29\2019-10-30_x8_n10W_last'
small = r'C:\Users\17720\Desktop\Python\xbx_stock\America\2019-10-29\2019-10-30_x9_n10W_last'

first = []
second = []

for root, dirs, files in os.walk(r'{}'.format(big)):
    for file in files:
        first.append(file)
print(first)
for root, dirs, files in os.walk(r'{}'.format(small)):
    for file in files:
        second.append(file)
print(second)
last = list(set(first).difference(set(second)))
last2 = list(set(second).difference(set(first)))
print(list(set(first).difference(set(second))))
print(list(set(second).difference(set(first))))
for file in first:
    df = pd.read_csv(r'{}\{}'.format(big,file),
                     index_col=['时间'])
    df = df[['当前对低涨幅']]
    df.plot()
    plt.title('{}'.format(file))
    plt.show()
# for file in last:
#     df = pd.read_csv(r'{}\{}'.format(big,file),
#                      index_col=['时间'])
#     df = df[['当前对低涨幅']]
#     df.plot()
#     plt.title('{}'.format(file))
#     plt.show()
# for file in last2:
#     df = pd.read_csv(r'{}\{}'.format(small,file),
#                      index_col=['时间'])
#     df = df[['当前对低涨幅']]
#     df.plot()
#     plt.title('{}'.format(file))
#     plt.show()
