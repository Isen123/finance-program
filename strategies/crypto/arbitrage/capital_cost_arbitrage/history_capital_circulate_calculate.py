import os
import pandas as pd
from urllib.request import urlopen
from history_capital_basic_caculate import calculate_profit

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


if __name__ == '__main__':
    real_message = [os.getenv("API_KEY"), os.getenv("API_SECRET"), os.getenv("API_PASSPHRASE"), False, '0']
    contracts = get_coin()
    data1 = {}
    for i in contracts:
        try:
            result = calculate_profit(real_message, i)[0]
            data1[i] = round(result, 5)
        except:
            pass
        profit_result = sorted(data1.items(), key=lambda x: x[1], reverse=True)
        print(profit_result)
