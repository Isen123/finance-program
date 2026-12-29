import pandas as pd
import datetime
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)


def analyse(stock, buyDay, klineMin, gapPrice):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option'
                     r'_strategies\weightPrice_stratege\analyse\stock_addOption_dat'
                     r'a\{}\{}\{}\{}\{}min'.format(stock, year, month, day, klineMin))
    for index, row in df.iterrows():
        p2_average = row['p2_ave']
        p3_average = row['p3_ave']
        n2_average = row['n2_ave']
        n3_average = row['n3_ave']
        if p2_average != 0 and p3_average != 0 and n2_average != 0 and n3_average != 0:
            average_weight = (row['average_price'] + 2 * gapPrice - row['strike_p2']) / gapPrice
            call_average_weighPrice = round(p3_average * average_weight + p2_average * (1 - average_weight), 3)
            put_average_weighPrice = round(n2_average * average_weight + n3_average * (1 - average_weight), 3)
            averageCP = call_average_weighPrice / put_average_weighPrice
            df.loc[index, 'averageCP'] = averageCP
        else:
            df.loc[index, 'averageCP'] = 0
    print(df)
    print('df简洁版：')
    df = df[['startT', 'average_price', 'strike_p2', 'averageCP']]
    print(df)


if __name__ == '__main__':
    the_buyDay = '2023-04-10'
    analyse('SPY', the_buyDay, 1, 1)
