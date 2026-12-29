import pandas as pd

month_data = pd.DataFrame([[1, 2, 3, 4, 5, 6, 7, 8]],
                          columns=['ID', 'CP', 'num', 'theory', 'real', 'lowerStan', 'gain', 'maxGain'])
# print(month_data)
print('输入季：')
season = input()
month_data.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tig'
                  r'er\Company_Option\data\2022\{}'.format(season), index=False)
