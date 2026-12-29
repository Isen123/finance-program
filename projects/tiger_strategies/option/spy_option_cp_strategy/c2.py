# n = 2
# long = len(times)
# df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engine'
#                  r'er\Tiger\spy_option_cp_strategy\month_cp\{}'.format(times[0]))
# while long > n:
#     df1 = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engine'
#                       r'er\Tiger\spy_option_cp_strategy\month_cp\{}'.format(times[n]))
#     df = pd.concat([df, df1], axis=0)
#     n += 2
import pandas as pd

def x():

     times=['2022-01','2204','2022-03']
     for i in range(len(times)):
          locals()['df' + str(i)] = times[i]
     print(df0)

x()