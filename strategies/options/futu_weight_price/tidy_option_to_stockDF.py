import pandas as pd
import datetime
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def clean_oneKline(df_option, startT, endT):
    df_option['amount'] = df_option['volume'] * df_option['price']
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = datetime.datetime.strptime(endT, "%Y-%m-%d %H:%M:%S")
    df_option['time'] = pd.to_datetime(df_option['time'], format="%Y-%m-%d %H:%M:%S")
    dfx = df_option[startT <= df_option['time']]
    dfx = dfx[dfx['time'] < endT]
    if dfx.empty:
        dfx = pd.DataFrame()
        average_price = 0
    else:
        dfx['total_amount'] = dfx['amount'].cumsum()
        dfx['total_volume'] = dfx['volume'].cumsum()
        average_price = dfx.iloc[-1]['total_amount'] / dfx.iloc[-1]['total_volume']
    return average_price, dfx


def calculate_oneRow_average(stock, buyDay, row, PN):
    if PN[0] == 'p':
        right = 'call'
    else:
        right = 'put'
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\op'
                     r'tion_strategies\data_gather\option_trades_'
                     r'new_coin_1h\{}\{}\{}\{}\{}-{}'.format(stock, year, month, day, right, row['strike_{}'.format(PN)]))
    startT = row['startT']
    endT = row['endT']
    print('[{}]到[{}]  {}的{}-{}-{}总览'.format(startT, endT, stock, right, PN, row['strike_{}'.format(PN)]))
    print(df)
    print('提取整理[{}]到[{}]：'.format(startT, endT))
    average_price, dfx = clean_oneKline(df, startT, endT)
    print(dfx)
    return average_price


def tidy(stock, buyDay, klineMin, gapPrice):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_stra'
                     r'tege\analyse\stock_cleaned_data\{}\{}\{}\{}\{}min'.format(stock, year, month, day, klineMin))
    for index, row in df.iterrows():
        df.loc[index, 'strike_p2'] = float(
            "%.1f" % (row['average_price'] - row['average_price'] % gapPrice)) + 2 * gapPrice
        df.loc[index, 'strike_p3'] = float(
            "%.1f" % (row['average_price'] - row['average_price'] % gapPrice)) + 3 * gapPrice
        df.loc[index, 'strike_n2'] = float(
            "%.1f" % (row['average_price'] - row['average_price'] % gapPrice)) - 1 * gapPrice
        df.loc[index, 'strike_n3'] = float(
            "%.1f" % (row['average_price'] - row['average_price'] % gapPrice)) - 2 * gapPrice
    print(df)
    for index, row in df.iterrows():
        p2_ave = calculate_oneRow_average(stock, buyDay, row, 'p2')
        p3_ave = calculate_oneRow_average(stock, buyDay, row, 'p3')
        n2_ave = calculate_oneRow_average(stock, buyDay, row, 'n2')
        n3_ave = calculate_oneRow_average(stock, buyDay, row, 'n3')
        df.loc[index, 'p2_ave'] = p2_ave
        df.loc[index, 'p3_ave'] = p3_ave
        df.loc[index, 'n2_ave'] = n2_ave
        df.loc[index, 'n3_ave'] = n3_ave
    print(df)
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_stratege\ana' \
          r'lyse\stock_addOption_data\{}\{}\{}\{}'.format(stock, year, month, day)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}min'.format(way, klineMin), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    the_buyDay = '2023-04-10'
    tidy('SPY', the_buyDay, 1, 1)
