import pandas as pd
from Hedge_Arbitrage.Ha_signal import in_signal, out_signal
from Hedge_Arbitrage.Hedge_order_operate import shrink_in, expand_in, out
import time

'''
套利标的对：
BTC-USDT-SWAP，BTC-USD-SWAP
BTC-SWAP，BTC-当季
BTC-SWAP，BTC-次周
BTC-当季，BTC-次季
'''

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 5000)

simulate_message = ["5d831e32-0216-4f38-b8a9-53e7d96f4e40",
                    "1FD33590CCEF3490918FA7DFCD862D06", "lyr917314", False, '2']
real_message = ["18f70283-982a-44a1-bd87-8e4b880707dd",
                "59CFEFACFC8DF3D087D97018E64D3E64", "lyr917314", False, '0']

# 监控标的(短期优先长期，BTC有限ETH)
# 短期标的，长期标的，shrink进场率，expand进场率，shrink出场率，expand出场率，杠杆，usdt买入张数，usd倍率，usdt合约价值，币本位合约价值
instid_pair1 = ['BTC-USDT-SWAP', 'BTC-USDT-210409', 0.01, -0.1, 0, 0, 100, 10, 6, 0.01, 100]
instid_pair2 = ['BTC-USD-SWAP', 'BTC-USD-210409', 0.01, -0.1, 0.01, 0, 100, 10, 6, 0.01, 100]
instid_pair3 = ['ETH-USDT-SWAP', 'ETH-USDT-210409', 0.01, -0.1, 0, 0, 70, 20, 10, 0.1, 10]

instid_pair4 = ['BTC-USDT-SWAP', 'BTC-USDT-210416', 0.02, -0.1, 0, 0, 100, 10, 6, 0.01, 100]
instid_pair5 = ['BTC-USD-SWAP', 'BTC-USD-210416', 0.02, -0.1, 0, 0, 100, 10, 6, 0.01, 100]
instid_pair6 = ['ETH-USDT-SWAP', 'ETH-USDT-210416', 0.02, -0.1, 0, 0, 70, 20, 10, 0.1, 10]

instid_pair7 = ['BTC-USDT-SWAP', 'BTC-USDT-210625', 0.08, 0.04, 0.06, 0.06, 100, 10, 6, 0.01, 100]
instid_pair8 = ['BTC-USD-SWAP', 'BTC-USD-210625', 0.09, 0.05, 0.06, 0.08, 100, 10, 6, 0.01, 100]
instid_pair9 = ['ETH-USDT-SWAP', 'ETH-USDT-210625', 0.08, 0.04, 0.06, 0.06, 70, 20, 10, 0.1, 10]

instid_pairs = [instid_pair1, instid_pair2, instid_pair3, instid_pair4, instid_pair5,
                instid_pair6, instid_pair7, instid_pair8, instid_pair9]


def in_implement(message, instid_pair):
    in_signal_result = in_signal(message, instid_pair)
    in_sig, price_list = in_signal_result[0], in_signal_result[1]
    if in_sig == 'open eq is not enough' or in_sig == 'waiting for in chance...':
        pass
    while in_sig == 'open shrink':
        shrink_in(message, instid_pair, price_list)
        in_signal_result = in_signal(message, instid_pair)
        in_sig, price_list = in_signal_result[0], in_signal_result[1]
    while in_sig == 'open expand':
        expand_in(message, instid_pair, price_list)
        in_signal_result = in_signal(message, instid_pair)
        in_sig, price_list = in_signal_result[0], in_signal_result[1]


def out_implement(message, instid_pair):
    out_sig = out_signal(instid_pair)
    if out_sig == 'no position' or out_sig == 'waiting for out chance...':
        pass
    while out_sig == 'close shrink' or out_sig == 'close expand':
        out(message, instid_pair)
        out_sig = out_signal(instid_pair)


if __name__ == '__main__':
    while True:
        for instid_pair in instid_pairs:
            # try:
            out_implement(simulate_message, instid_pair)
            in_implement(simulate_message, instid_pair)
            time.sleep(4)
            # except:
            #     print('maybe url wrong!!!!!!!!!!!!!!!!!!!!!!!')
