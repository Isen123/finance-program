import pandas as pd
import datetime
from copy import deepcopy
import os

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 35)


def analyse(stock, year, month):
    df = pd.read_csv(r'C:\Users\17720\Desktop\python\financial engineer\Futu\option_strategies\weightP'
                     r'rice_stratege\analyse\1m_analyse_data\{}\{}\{}'.format(stock, year, month))
    print(df)


if __name__ == '__main__':
    analyse('QQQ', '2023', '5')
