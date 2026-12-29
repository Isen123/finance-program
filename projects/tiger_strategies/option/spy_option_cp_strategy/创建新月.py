import pandas as pd

month_data = pd.DataFrame([[2, 2, 2, 2, 2]], columns=['time', 'cp_ratio', 'high', 'open', 'close'])
# print(month_data)
print('输入年：')
year = input()
print('输入月：')
month = input()
month_data.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\Lighthouse_Option\month_cp\{}-{}'.format(year,month), index=False)
