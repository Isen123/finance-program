import okex.Account_api as Account


def account_message(message, id_pair):
    """
     api_key="5d831e32-0216-4f38-b8a9-53e7d96f4e40"
     secret_key="1FD33590CCEF3490918FA7DFCD862D06"

     返回参数（单位均为指定币种）：
     availEq	可用保证金
     ccy		币种
     disEq		美金层面币种折算权益（不重要）
     eq	    	币种总权益
     frozenBal	冻结保证金
     mgnRatio	保证金率（算法未知）
     upl	    未平仓盈亏
    """
    # account api
    api_key, secret_key, passphrase, f, flag = message[0], message[1], message[2], message[3], message[4]
    accountAPI = Account.AccountAPI(api_key, secret_key, passphrase, f, flag)
    # 查看账户余额  Get Balance
    # usdt_result = accountAPI.get_account('USDT')['new_coin_1h'][0]['details'][0]['availEq']
    short_id_pair, long_id_pair = id_pair[0], id_pair[1]
    short_max_open = accountAPI.get_maximum_trade_size(short_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
    long_max_open = accountAPI.get_maximum_trade_size(long_id_pair, 'cross', 'USDT')['new_coin_1h'][0]
    # short_now_lever = accountAPI.get_leverage(short_id_pair, 'cross')['new_coin_1h'][0]['lever']
    # long_now_lever = accountAPI.get_leverage(long_id_pair, 'cross')['new_coin_1h'][0]['lever']
    return [short_max_open['maxBuy'], long_max_open['maxBuy']]


if __name__ == '__main__':
    simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                        "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
    real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                    "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']
    a = account_message(simulate_message, ['ETH-USDT-SWAP', 'ETH-USDT-210416'])
    print(a)
