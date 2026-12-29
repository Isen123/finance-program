import pandas as pd
import datetime
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def clean_oneKline(df_stock, startT, endT):
    goal_index = 0
    for index, row in df_stock.iterrows():
        the_time = datetime.datetime.strptime(row['time'], "%Y-%m-%d %H:%M:%S")
        if startT <= the_time < endT:
            goal_index += 1
        else:
            break
    dfx = df_stock[:goal_index].copy()
    df_stock = df_stock[goal_index:].copy()
    df_stock = df_stock.reset_index(inplace=False, drop=True)
    # print(df_stock)
    # print(dfx)
    dfx['total_amount'] = dfx['amount'].cumsum()
    dfx['total_volume'] = dfx['volume'].cumsum()
    average_price = dfx.iloc[-1]['total_amount'] / dfx.iloc[-1]['total_volume']
    data = {'startT': [startT], 'endT': [endT], 'open': [dfx.iloc[0]['price']],
            'close': [dfx.iloc[-1]['price']],
            'high': [dfx['price'].max()], 'low': [dfx['price'].min()], 'amount': [dfx.iloc[-1]['total_amount']],
            'volume': [dfx.iloc[-1]['total_volume']], 'average_price': [average_price]}
    df = pd.DataFrame(data)
    print(df)
    return df, df_stock


def analyse(stock, database, buyDay, klineMin):
    t = buyDay
    year = int(str(t).split()[0].split('-')[0])
    month = int(str(t).split()[0].split('-')[1])
    day = int(str(t).split()[0].split('-')[2])
    df_stock = pd.read_csv(
        r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\data_gather\stoc'
        r'k_tick_data({})\{}\{}\{}\{}'.format(database, stock, year, month, day))
    df_stock['amount'] = df_stock['volume'] * df_stock['price']
    # 估算开始时间
    start_hour = df_stock.iloc[0]['time'][11:13]
    startT = '{} {}:30:00'.format(buyDay, start_hour)
    startT = datetime.datetime.strptime(startT, "%Y-%m-%d %H:%M:%S")
    endT = startT + datetime.timedelta(minutes=klineMin)
    df = pd.DataFrame()
    # 错误数据检测（可选）
    # for index, row in df_stock.iterrows():
    #     if row['price'] == 315.92:
    #         print(df_stock.loc[index])
    #         print(index)
    # 执行
    while True:
        dfx, df_stock = clean_oneKline(df_stock, startT, endT)
        startT = startT + datetime.timedelta(minutes=klineMin)
        endT = startT + datetime.timedelta(minutes=klineMin)
        df = df.append(dfx)
        print(df)
        if df_stock.empty:
            break
    df = df.reset_index(inplace=False, drop=True)
    print('最终结果：')
    print(df)
    # 创建文件夹
    way = r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_stratege\ana' \
          r'lyse\stock_cleaned_data\{}\{}\{}\{}'.format(stock, year, month, day)
    try:
        os.makedirs(way)
    except:
        pass
    df.to_csv(r'{}\{}min'.format(way, klineMin), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    the_database = 'tigerNew'
    the_buyDay = '2023-04-10'
    analyse('SPY', the_database, the_buyDay, 1)
