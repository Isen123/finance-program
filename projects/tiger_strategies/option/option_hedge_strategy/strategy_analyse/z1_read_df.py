import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option_hedge_strategy\s'
                 r'trategy_analyse\META_option_buyWay_data\2022\11\25\buyWays\2022-11-25 (tod-p2) (p110.0-c113.0)')

print(df)
