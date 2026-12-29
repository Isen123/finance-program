import pandas as pd
import datetime
from copy import deepcopy
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def one_analyse(stock, in_percent):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\volatil'
                     r'ityHedge_stratege\VH_data\{}_new'.format(stock))
    del df['volume']
    low = df.iloc[0]['low']
    high = df.iloc[0]['high']
    for index, row in df.iterrows():
        if row['low'] < low:
            df.loc[index, 'newL'] = 'newLow'
            low = row['low']
        if row['high'] > high:
            # df.loc[index, 'high_sit'] = 'new_high'
            high = row['high']
        if (1 + in_percent) < high / row['low']:
            df.loc[index, 'newL'] = 'newLow'
            low = row['low']
            high = row['high']
            df.loc[index, 'sit'] = 'lowRe'
        # if row['high'] / low > (1 + in_percent):
        #     df.loc[index, 'high_sit'] = 'new_high'
        #     low = row['low']
        #     high = row['high']
        #     df.loc[index, 'sit'] = 'high_reset'

        df.loc[index, 'low_num'] = low
        df.loc[index, 'high_num'] = high
        premium = row['high'] / low
        df.loc[index, 'premium'] = premium
        if premium > in_percent + 1:
            df.loc[index, 'signal'] = 'buy_in'

    print(df)


if __name__ == '__main__':
    one_analyse('UVXY', 0.45)
