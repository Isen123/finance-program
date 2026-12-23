import pandas as pd
import requests
import matplotlib.pyplot as plt
from datetime import datetime
import matplotlib.dates as mdates
import os
import time
from urllib.request import urlopen




def delivry_contract_match():
    #收集四个合约
    url = r'https://www.okx.com/priapi/v5/public/open-interest?t=1654082304752&instType=FUTURES'
    df = urlopen(url).read().decode('utf-8')
    print(df)
    #检索次季与当季片段


if __name__ == '__main__':
    delivry_contract_match()