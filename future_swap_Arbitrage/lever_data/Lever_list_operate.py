import pandas as pd
from urllib.request import urlopen

pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)
pd.set_option('display.max_columns', 50)


def lever_list_operates(flag, lever_name):
    """可以输入合约，杠杆币"""
    global df
    name_list = lever_name.split('-', 3)
    list_long = len(name_list)
    if list_long == 2:
        try:
            df = pd.read_csv(r'C:\Users\17720\Desktop\python\finan'
                             r'cial engineer\OKEx\OKEx_API\Hedge_'
                             r'Arbitrage\lever_data\real\{}'.format(lever_name))
        except:
            uly1 = lever_name.split('-', 3)[0]
            uly2 = lever_name.split('-', 3)[1]
            print(uly1,uly2)
            url = r'https://www.okex.win/priapi/v5/public/tier?' \
                  r'instType=MARGIN&limit=20&instId={}-{}'.format(uly1, uly2)
            data = urlopen(url).read().decode('utf-8')
            df = eval(data)
            df = df['new_coin_1h']
            df = pd.DataFrame(df)
            df.to_csv(r'C:\Users\17720\Desktop\python\finan'
                      r'cial engineer\OKEx\OKEx_API\Hedge_Ar'
                      r'bitrage\lever_data\real\{}'.format(lever_name), index=False)
            df.to_csv(r'C:\Users\17720\Desktop\python\finan'
                      r'cial engineer\OKEx\OKEx_API\Hedge_Ar'
                      r'bitrage\lever_data\simulate\{}'.format(lever_name), index=False)
    elif list_long == 3:
        if flag == '2':
            with open(r'C:\Users\17720\Desktop\python\financ'
                      r'ial engineer\OKEx\OKEx_API\Hedge_Arbitrage\lever_data\simulate\{}'.format(
                            lever_name), 'r', encoding='utf-8') as df:
                df = df.read()
            df = eval(df)
            df = df['new_coin_1h']
            df = pd.DataFrame(df)
        elif flag == '0':
            try:
                df = pd.read_csv(r'C:\Users\17720\Desktop\python\finan'
                                 r'cial engineer\OKEx\OKEx_API\Hedge_'
                                 r'Arbitrage\lever_data\real\{}'.format(lever_name))
            except:
                instType = lever_name.split('-', 3)[2]
                uly1 = lever_name.split('-', 3)[0]
                uly2 = lever_name.split('-', 3)[1]
                url = r'https://www.okex.win/priapi/v5/publ' \
                      r'ic/tier?&instType={}&limit=20&uly={}-{}'.format(instType, uly1, uly2)
                data = urlopen(url).read().decode('utf-8')
                df = eval(data)
                df = df['new_coin_1h']
                df = pd.DataFrame(df)
                df.to_csv(r'C:\Users\17720\Desktop\python\finan'
                          r'cial engineer\OKEx\OKEx_API\Hedge_Ar'
                          r'bitrage\lever_data\real\{}'.format(lever_name), index=False)
    return df


if __name__ == '__main__':
    # for x in ['BTC', 'ETH']:
    #     for y in ['USD', 'USDT']:
    #         for z in ['SWAP', 'FUTURES']:
    #             lever_list_operates('2', '{}-{}-{}'.format(x, y, z))
    a=lever_list_operates('0', 'ATOM-USDT')
    print(a)

