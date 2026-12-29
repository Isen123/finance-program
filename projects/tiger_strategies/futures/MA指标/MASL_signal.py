import os
import urllib.request
import pandas as pd

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.float_format', lambda x: '%.4f' % x)


def sig(MA_num, name):
    host = 'http://alirm-gbft.konpn.com'
    path = '/query/comkm'
    appcode = os.getenv("API_APPCODE")
    querys = 'period=15M&pidx=2&psize={}&symbol={}&withlast=2'.format(MA_num + 20, name)
    url = host + path + '?' + querys

    request_result = urllib.request.Request(url)
    request_result.add_header('Authorization', 'APPCODE ' + appcode)
    response = urllib.request.urlopen(request_result)
    content = response.read()
    content = str(content)
    df = content.split('[', maxsplit=1)[-1]
    df = df.rstrip("]}'") + '}'
    df = pd.DataFrame(eval(df))
    df = df.iloc[::-1]
    df.rename(columns={'D': 'time', 'O': 'open', 'C': 'close',
                       'H': 'high', 'L': 'low', 'V': 'volume'}, inplace=True)
    df = df[['time', 'open', 'close', 'high', 'low', 'volume']]
    MA = 'MA{}'.format(MA_num)
    df[MA] = df['close'].rolling(MA_num).mean()

    # up in condition
    condition1 = df['low'].shift(1) < df[MA].shift(1)
    condition2 = df['low'] < df[MA]
    condition3 = df['close'] > df[MA]
    df.loc[condition1 & condition3, 'in signal'] = 'up in!'
    df.loc[condition2 & condition3, 'in signal'] = 'up in!'

    # down in condition
    condition1 = df['high'].shift(1) > df[MA].shift(1)
    condition2 = df['high'] > df[MA]
    condition3 = df['close'] < df[MA]
    df.loc[condition1 & condition3, 'in signal'] = 'down in!'
    df.loc[condition2 & condition3, 'in signal'] = 'down in!'

    # up to down condition
    condition1 = df['close'] < df[MA]
    df.loc[condition1, 'change signal'] = 'up to down!'

    # down to up condition
    condition1 = df['close'] > df[MA]
    df.loc[condition1, 'change signal'] = 'down to up!'

    in_sig = df.iloc[-1]['in signal']
    change_sig = df.iloc[-1]['change signal']
    print(df)
    return in_sig, change_sig


a = sig(27, 'CMEES')
print(a)
