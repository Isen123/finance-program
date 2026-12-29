import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)

'''
endRatioT指以today买法，当日结束时卖出取得的收益（已除2）
'''


def read(stock, year_momth):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option_hedge_strate'
                     r'gy\strategy_analyse\AAA_singleOption_analyseData\{}\{}'.format(year_momth, stock))
    '''10测算组'''
    index_num = 1
    for index, row in df.iterrows():
        if row['p2t_high'] >= 10:
            index_num = df.loc[index, 'p2t_t10_result'] = 1.08 * index_num
        else:
            index_num = df.loc[index, 'p2t_t10_result'] = (df.loc[index, 'endRatioT'] / 100 + 1) * index_num
    '''15测算组'''
    # index_num = 1
    # for index, row in df.iterrows():
    #     if row['p2t_high'] >= 15:
    #         index_num = df.loc[index, 'p2t_t15_result'] = 1.13 * index_num
    #     else:
    #         index_num = df.loc[index, 'p2t_t15_result'] = (df.loc[index, 'endRatioT']/100+1) * index_num
    return df


if __name__ == '__main__':
    year_momth = '2023-02'
    for stockName in ['SPY', 'QQQ', 'TSLA', 'AAPL', 'AMZN', 'META']:
        # for stockName in ['AAPL','TSLA']:
        df = read(stockName, year_momth)
        print('\n{}结果：'.format(stockName))
        print(df)
