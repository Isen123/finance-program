from tigeropen.common.consts import Language
from tigeropen.common.util.signature_utils import read_private_key
from tigeropen.tiger_open_config import TigerOpenClientConfig
from tigeropen.trade.trade_client import TradeClient


# 期货账户
def future_account_information(account):
    def get_client_config():
        client_config = TigerOpenClientConfig(sandbox_debug=False)
        client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\secret\tiger_private_key.txt')
        client_config.tiger_id = '20150599'
        # 模拟20200114180859493,综合446812,环球U3687287
        client_config.account = '{}'.format(account)
        client_config.language = Language.en_US
        return client_config

    client_config = get_client_config()
    trade_client = TradeClient(client_config)
    success = False
    informations = ''
    while not success:
        try:
            informations = trade_client.get_assets(account=client_config.account,
                                                   sub_accounts=None,
                                                   segment=True,
                                                   market_value=False)
            success = True
        except:
            success = False
    data = str(informations)
    data = data[data.index("'C': CommoditySegment("):]
    data = data[:data.index(")}), 'market_values'")]
    data = data[data.index("{'accrued_cas"):]
    data = eval(data)
    return data


# 股票账户
def stock_account_information(account):
    def get_client_config():
        client_config = TigerOpenClientConfig(sandbox_debug=False)
        client_config.private_key = read_private_key(r'C:\Users\17720\Desktop\secret\tiger_private_key.txt')
        client_config.tiger_id = '20150599'
        # 模拟20200114180859493,综合446812,环球U3687287
        client_config.account = '{}'.format(account)
        client_config.language = Language.en_US
        return client_config

    information = ''
    client_config = get_client_config()
    trade_client = TradeClient(client_config)
    success = False
    while not success:
        try:
            information = trade_client.get_assets(account=client_config.account,
                                                  sub_accounts=None,
                                                  segment=True,
                                                  market_value=False)
            success = True
        except:
            success = False
    data = str(information)
    data = data[data.index("'S': SecuritySegment("):]
    data = data[:data.index(", 'regt_equity': inf, 're")]
    data = data[data.index("{'accrued_cas"):]
    data = data + '}'
    data = eval(data)
    return data


if __name__ == '__main__':
    b = stock_account_information(20200114180859493)
    print(b)
