import pandas as pd
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 50)


def analyse_oneOption(stock, year_month):
    df = pd.DataFrame()
    year = int(str(year_month).split('-')[0])
    month = int(str(year_month).split('-')[1])
    days = os.listdir(r'C:\Users\17720\Desktop\python\financial engineer\Ti'
                      r'ger\option_strategies\option_hedge_strategy\strateg'
                      r'y_analyse\premium_rate\{}\{}'.format(year, month))
    days = [int(x) for x in days]
    days = sorted(days)
    for day in days:
        goalDay = str(pd.datetime(year, month, day))[:10]
        dates = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Ti'
                            r'ger\option_strategies\option_hedge_strategy\strateg'
                            r'y_analyse\premium_rate\{}\{}\{}'.format(year, month, day))
        try:
            premiumRate = float(dates[dates['name'] == stock]['premiumRate'])
            df.loc[df.shape[0], 'name'] = stock
            df.loc[df.shape[0] - 1, 'time'] = goalDay
            df.loc[df.shape[0] - 1, 'premiumRate'] = premiumRate
        except:
            pass
    # print(df)
    return df


if __name__ == '__main__':
    year_month = '2023-02'
    # analyse_oneOption('AMZN', year_month)
    for stockName in ['SPY', 'QQQ', 'TSLA', 'AAPL', 'AMZN', 'META']:
        print('\n{}结果：'.format(stockName))
        df = analyse_oneOption(stockName, year_month)
        print(df)
