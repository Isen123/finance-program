import pandas as pd
import okex.Public_api as Public

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)


def get_usdt_future_object():
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    api_key, secret_key, passphrase, f, flag = real_message[0], real_message[1], real_message[2], real_message[3], \
                                               real_message[4]
    publicAPI = Public.PublicAPI(api_key, secret_key, passphrase, False, flag)
    # 获取交易产品基础信息  Get instrument
    result = publicAPI.get_instruments('FUTURES')
    result = result['new_coin_1h']
    df = pd.DataFrame(result)
    future_coin = set(list(df['uly']))
    del_coin = []
    for i in future_coin:
        if i.split('-', 3)[1] == 'USD':
            del_coin.append(i)

    future_coin = future_coin.difference(del_coin)
    print(future_coin)
    return future_coin
