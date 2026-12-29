import pandas as pd
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def analyse_oneOption(stock, year_month):
    df = pd.DataFrame()
    year = int(str(year_month).split('-')[0])
    month = int(str(year_month).split('-')[1])
    days = os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\option'
                      r'_hedge_strategy\strategy_analyse\price_rate\{}\{}'.format(year, month))
    days = [int(x) for x in days]
    days = sorted(days)
    for day in days:
        goalDay = str(pd.datetime(year, month, day))[:10]
        dates = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Tiger\option_strategies\op'
                            r'tion_hedge_strategy\strategy_analyse\price_rate\{}\{}\{}'.format(year, month, day))
        try:
            df.loc[df.shape[0], 'name'] = stock
            df.loc[df.shape[0] - 1, 'time'] = goalDay
            stockOpen = float(dates[dates['name'] == stock]['stockOpen'])
            df.loc[df.shape[0] - 1, 'stockOpen'] = stockOpen

            premium_call = float(dates[dates['name'] == stock]['premium_call'])
            df.loc[df.shape[0] - 1, 'premium_call'] = premium_call
            premium_put = float(dates[dates['name'] == stock]['premium_put'])
            df.loc[df.shape[0] - 1, 'premium_put'] = premium_put

            c2openWeighPrice = float(dates[dates['name'] == stock]['c2openWeighPrice'])
            df.loc[df.shape[0] - 1, 'c2openWeighPrice'] = c2openWeighPrice
            p2openWeighPrice = float(dates[dates['name'] == stock]['p2openWeighPrice'])
            df.loc[df.shape[0] - 1, 'p2openWeighPrice'] = p2openWeighPrice

            c2ratio = float(dates[dates['name'] == stock]['c2ratio'])
            df.loc[df.shape[0] - 1, 'c2ratio'] = c2ratio
            p2ratio = float(dates[dates['name'] == stock]['p2ratio'])
            df.loc[df.shape[0] - 1, 'p2ratio'] = p2ratio

        except:
            pass
    # print(df)
    return df


if __name__ == '__main__':
    year_month = '2023-03'
    # analyse_oneOption('AMZN', year_month)
    for stockName in ['SPY', 'QQQ']:
        print('\n{}结果：'.format(stockName))
        df = analyse_oneOption(stockName, year_month)
        print(df)
