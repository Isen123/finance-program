import os
import pandas as pd
from urllib.request import urlopen
import okex.Public_api as Public
import datetime
import time

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def get_coin():
    url = r'https://www.okex.win/v2/perpetual/pc/public/contracts/tickers?type=USDT&t=1618380023324'
    data = urlopen(url).read().decode('utf-8')
    data = data.split(':', maxsplit=2)[-1]
    data = data.rstrip(',"detailMsg":"","error_code":"0","error_message":"","msg":""}')
    false = null = true = ''
    data = eval(data)
    df = pd.DataFrame(data)
    contracts = []
    for i in range(0, df.shape[0]):
        contract = df.iloc[i]['contract']
        contracts.append(contract)
    return contracts


def get_now_capital(real_message, contract):
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)
    result = publicAPI.get_funding_rate(contract)
    fundingRate = result['new_coin_1h'][0]['fundingRate']
    nextFundingRate = result['new_coin_1h'][0]['nextFundingRate']
    return round(float(fundingRate), 7), round(float(nextFundingRate), 7)


if __name__ == '__main__':
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    contracts = get_coin()
    data1 = {}
    for i in contracts:
        result = get_now_capital(real_message, i)
        data1[i] = round(result[0], 7)
        profit_result = sorted(data1.items(), key=lambda x: x[1], reverse=True)
        print(profit_result)
