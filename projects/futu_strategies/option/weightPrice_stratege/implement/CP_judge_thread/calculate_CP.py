import urllib3
from get_stock_trades import spider_all_stockTrades
from get_option_trades import spider_allSt_allOp
from futu import *

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5)


def calculate_all_CP(stock_list, endDay, buyDay, gapPrice_list, endHour, headerMessages):
    df_ave = spider_all_stockTrades(stock_list, buyDay, endHour, headerMessages)
    # print(df_ave)
    stock_list = list(df_ave['name'])
    stock_ave_list = list(df_ave['ave1'])
    df = spider_allSt_allOp(stock_list, endDay, stock_ave_list, gapPrice_list, endHour, headerMessages)
    df = pd.merge(df, df_ave)
    # print(df)
    for index, row in df.iterrows():
        df.loc[index, 'Strike_c2'] = row['ave1'] - row['ave1'] % row['gapPrice'] + 2 * row['gapPrice']
        df.loc[index, 'Strike_p2'] = row['ave1'] - row['ave1'] % row['gapPrice'] - 1 * row['gapPrice']
    for index, row in df.iterrows():
        df.loc[index, 'percent'] = (row['ave1'] + 2 * row['gapPrice'] - row['Strike_c2']) / row['gapPrice']
    # 计算CP
    for index, row in df.iterrows():
        df.loc[index, 'c2Ave'] = round(row['c3'] * row['percent'] + row['c2'] * (1 - row['percent']), 3)
        df.loc[index, 'p2Ave'] = round(row['p2'] * row['percent'] + row['p3'] * (1 - row['percent']), 3)
    df['CP'] = round(df['c2Ave'] / df['p2Ave'], 3)
    # 计算CCP
    for index, row in df.iterrows():
        df.loc[index, 'c1Ave'] = round(row['c2'] * row['percent'] + row['c1'] * (1 - row['percent']), 3)
        df.loc[index, 'p1Ave'] = round(row['p1'] * row['percent'] + row['p2'] * (1 - row['percent']), 3)
    df['CCP'] = round(df['c1Ave'] / df['p1Ave'], 3)
    df = df[['name', 'CP', 'CCP', 'Strike_c2', 'Strike_p2', 'c2_XO', 'p2_XO']]
    print('即将进行CP算法过滤：')
    print(df)
    # 算法设计
    for index, row in df.iterrows():
        if row['CP'] >= 0.95 or row['CCP'] >= 1:
            df.loc[index, 'signal'] = 'call'
            df.loc[index, 'goalRate'] = 0.5
            # 对SPY附加个性化条件
            if row['name'] == 'SPY':
                if row['CP'] >= 0.95 and row['CCP'] >= 1:
                    pass
                else:
                    df = df.drop(index)
        elif row['CP'] < 0.75 and row['CCP'] < 0.85:
            df.loc[index, 'signal'] = 'put'
            df.loc[index, 'goalRate'] = 0.5
        else:
            df = df.drop(index)
    print('CP算法过滤结果：')
    print(df)
    return df


if __name__ == '__main__':
    the_account_number = 4870882
    the_endHour = 4
    the_buyDay = '2023-07-03'
    the_endDay = '2023-07-03'
    the_stock_list = ['QQQ', 'SPY']
    the_gapPrice_list = [1, 1]
    the_headerMessages = ['TigerTrade-Desktop/Win',
                          'Bearer eyJhbGciOiJFUzI1NiIsImtpZCI6IjVVQzB5NGhnUXUiLCJ0eXAiOiJKV1QifQ.eyJleHAiOjE2OTAyNjAzMTIsImlzcyI6IkdMT0JBTCIsIm5vbmNlIjoieVFGWDNGeWRMdDZEblBYT0dGTGxwcnFCRjMyZURJIn0.0i6iUINRWc93U9hETa3E854HnKS12543Av2SMTkS2gZQqpTk6Q2yHECFd0P-U5VYVjcVGIdtlm2XXpcD-QMrvw'
                          ]
    # calculate_one_CP('QQQ', the_endDay, the_buyDay, 1, the_endHour, the_headerMessages)
    df0 = calculate_all_CP(the_stock_list, the_endDay, the_buyDay, the_gapPrice_list, the_endHour, the_headerMessages)
    # 测试性保存
    df0.to_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightPrice_s'
               r'tratege\implement\test_df', index=False, encoding='utf-8-sig')
