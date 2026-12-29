import os
import pandas as pd
import numpy as np
import urllib3
import requests
import time
import math
import statistics
import json
import datetime
from dateutil.relativedelta import relativedelta
from save_history_okx import get_all_swap_name

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 7000)

"""
1.回测策略：本策略为eLSA2的改进型，中断的片段直接分割，重新建仓按名义价值，考虑单日多持仓计算代替简单累乘,单个持仓比率pos，最大持
仓量int(1/pos),超出最大持仓量的不建仓（若建仓则要纳入算法）
2.一级回测维度：eLSA连续n日数（nD）,elSA做空值（eLSAS），杠杆后止盈率（stpPrR），
杠杆后止损率（stpLsR），杠杆倍数（lv），仓位比率（pos）,交易所（exchange）,bar
3.二级回测维度：最低交易额（amtLmt）
"""


def standard_get_swapDf_dict_list(swapDf_dict, exchange, bar):
    if swapDf_dict:
        pass
    else:
        swapDf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_da'
                                  r'tabase\data\btc_{}\swap\all_swap\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_da'
                              r'tabase\data\btc_{}\swap\all_swap\{}\{}'.format(exchange, bar, nameStr))

            dfx['swap'] = nameStr
            swapDf_dict[nameStr] = dfx
    return swapDf_dict


def standard_get_eLSADf_dict_list(eLSADf_dict, exchange, bar):
    if eLSADf_dict:
        pass
    else:
        eLSADf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\eliteLSAccountRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\eliteLSAccountRatio\{}\{}'.format(exchange, bar, nameStr))
            # dfx['eLSA'] = nameStr
            eLSADf_dict[nameStr] = dfx
    return eLSADf_dict


def standard_get_eLSOIDf_dict_list(eLSOIDf_dict, exchange, bar):
    if eLSOIDf_dict:
        pass
    else:
        eLSOIDf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\eliteLSOIRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\eliteLSOIRatio\{}\{}'.format(exchange, bar, nameStr))

            # dfx['eLSOI'] = nameStr
            eLSOIDf_dict[nameStr] = dfx
    return eLSOIDf_dict


def standard_get_LSADf_dict_list(LSADf_dict, exchange, bar):
    if LSADf_dict:
        pass
    else:
        LSADf_dict = {}
        for nameStr in os.listdir(r'D:\python\financial engineer\AAA_data'
                                  r'base\data\btc_{}\LSAccountRatio\{}'.format(exchange, bar)):
            # print(nameStr)
            dfx = pd.read_csv(r'D:\python\financial engineer\AAA_data'
                              r'base\data\btc_{}\LSAccountRatio\{}\{}'.format(exchange, bar, nameStr))
            # dfx['LSA'] = nameStr
            LSADf_dict[nameStr] = dfx
    return LSADf_dict



def standard_getR_calculate_v2(lv, pos, stpPrR, stpLsR, direction, csv,
                               mmr=0.004, fee_rate=0.0005, slip=0.0005,
                               funding_rate=0.0):
    """
    逐仓杠杆收益计算（返回值都是基准为 1 的倍数：+20% => 1.2，-7% => 0.93，亏光/爆仓 => 0）

    参数：
      lv           杠杆倍数，如 10
      pos          仓位比例，0.3 = 3 成仓（占本金的 30%）
      stpPrR       止盈价位（价格倍数，基准 1 = 入场价）：
                   1.2 = 价格从 100 涨到 120 时止盈；10 = 涨到 10 倍（100→1000）止盈，实质不设止盈
                   1 = 回到入场价即止盈
      stpLsR       止损价位（价格倍数，基准 1 = 入场价）：
                   0.8 = 价格从 100 跌到 80 时止损；0 = 跌到 0 才止损，实质不设止损
                   1 = 回到入场价即止损
                   （空头方向相反：止盈价 = entry×(2-stpPrR)，止损价 = entry×(2-stpLsR)）
      direction    方向，"long" 做多 / "short" 做空
      csv          数据，csv 文件路径或 DataFrame（需有 open/high/low/close 列，time 列可选）
      mmr          维持保证金率，默认 0.004（0.4%，OKX 主流档位；山寨币可调大）
      fee_rate     单边手续费率，默认 0.0005（0.05%，开仓、平仓各收一次）
      slip         单边滑点率，默认 0.0005（0.05%，开仓、平仓都按不利方向滑）
      funding_rate 每 8 小时资金费率，默认 0（正数：多头付、空头收）

    返回：(maxLossLvR, maxPrftLvR, maxLossLvPsR, maxPrftLvPsR, endGetLvPsR)
      maxLossLvR   最大损失倍数（含杠杆）
      maxPrftLvR   最大收益倍数（含杠杆）
      maxLossLvPsR 最大损失倍数（含杠杆和仓位）
      maxPrftLvPsR 最大收益倍数（含杠杆和仓位）
      endGetLvPsR  最终收益倍数（含杠杆、仓位、手续费、滑点、爆仓）
    """
    # 参数检查
    direction = str(direction).strip().lower()
    if direction not in ("long", "short"):
        raise ValueError("direction 只能是 'long' 或 'short'")
    if lv <= 0 or pos <= 0:
        raise ValueError("lv / pos 必须为正数")
    if stpPrR < 1:
        raise ValueError("stpPrR 是价格倍数（基准 1 = 入场价），必须 >= 1")
    if stpLsR < 0 or stpLsR > 1:
        raise ValueError("stpLsR 是价格倍数（基准 1 = 入场价），必须在 0~1 之间")

    # 读数据并清理
    df = pd.read_csv(csv) if isinstance(csv, str) else csv.copy()
    df.columns = [str(c).strip().lower() for c in df.columns]
    for c in ("open", "high", "low", "close"):
        if c not in df.columns:
            raise ValueError("缺少列: %s" % c)
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.dropna(subset=["open", "high", "low", "close"])
    if "time" in df.columns:
        df = df.sort_values("time").drop_duplicates(subset="time")
    df = df.reset_index(drop=True)
    if len(df) == 0:
        raise ValueError("数据为空")

    long_ = direction == "long"
    fee_total = 2 * lv * fee_rate                        # 双边手续费（按保证金占比）

    # 把 OHLC 一次性取成列表（循环里用纯 Python 取值，避免 df.loc[i]/iloc[i] 的警告与开销）
    opens = df["open"].astype(float).tolist()
    highs = df["high"].astype(float).tolist()
    lows = df["low"].astype(float).tolist()
    n = len(df)

    # 入场价：第一根 open，按不利方向加滑点
    o0 = opens[0]
    entry = o0 * (1 + slip) if long_ else o0 * (1 - slip)

    # 止盈价 / 止损价 / 爆仓价
    # stpPrR / stpLsR 都是价格倍数（基准 1 = 入场价）
    #   多头：止盈价 = entry×stpPrR，止损价 = entry×stpLsR
    #   空头：方向相反，止盈价 = entry×(2-stpPrR)，止损价 = entry×(2-stpLsR)
    if long_:
        liq_px = entry * (1 + fee_rate - 1.0 / lv) / (1 - mmr)
        tp_px = entry * stpPrR
        sl_px = entry * stpLsR
    else:
        liq_px = entry * (1 + 1.0 / lv - fee_rate) / (1 + mmr)
        tp_px = entry * (2 - stpPrR)
        sl_px = entry * (2 - stpLsR)
    tp_on = tp_px > 0        # 空头 stpPrR>=2 时止盈价<=0，不可达 = 不设止盈
    sl_on = sl_px > 0        # stpLsR=0 时止损价=0，不可达 = 不设止损

    def gross_of(price):                                 # 某价格下的杠杆收益率（未扣费）
        r = (price - entry) / entry if long_ else (entry - price) / entry
        return lv * r

    # 逐根K线模拟
    max_r, min_r = 0.0, 0.0                              # 持仓期间最好/最差的浮动收益率
    final_r = None
    exit_idx = n - 1                                     # 默认最后一根（到期平仓）
    eps = 1e-9                                           # 浮点边界容差
    for i in range(n):
        o, h, l = opens[i], highs[i], lows[i]

        # 记录浮动极值（多头看 high/low，空头反过来）
        max_r = max(max_r, gross_of(h if long_ else l))
        min_r = min(min_r, gross_of(l if long_ else h))

        # 是否触发：爆仓 > 止损 > 止盈（最不利优先）
        if long_:
            liq_hit = l <= liq_px * (1 + eps)
            sl_hit = sl_on and l <= sl_px * (1 + eps)
            tp_hit = tp_on and h >= tp_px * (1 - eps)
        else:
            liq_hit = h >= liq_px * (1 - eps)
            sl_hit = sl_on and h >= sl_px * (1 - eps)
            tp_hit = tp_on and l <= tp_px * (1 + eps)

        if liq_hit:
            final_r = -1.0                               # 爆仓：本金亏光
            min_r = -1.0                                 # 爆仓后最大损失也是 -100%
        elif sl_hit:
            raw = min(o, sl_px) if long_ else max(o, sl_px)   # 跳空按开盘价成交
            final_r = gross_of(raw * (1 - slip) if long_ else raw * (1 + slip))
        elif tp_hit:
            final_r = gross_of(tp_px * (1 - slip) if long_ else tp_px * (1 + slip))

        if final_r is not None:
            exit_idx = i
            break

    if final_r is None:                                  # 到期：按最后 close 平仓
        c = float(df["close"].iloc[exit_idx])
        final_r = gross_of(c * (1 - slip) if long_ else c * (1 + slip))

    final_r -= fee_total                                 # 扣双边手续费

    # 资金费（默认0；按持仓跨过的8小时结算点计）
    if funding_rate != 0.0 and "time" in df.columns:
        try:
            def _ts(v):
                s = str(v).strip()
                if s.replace(".", "", 1).isdigit():
                    x = float(s)
                    return pd.to_datetime(x, unit="us" if x > 1e14 else ("ms" if x > 1e11 else "s"), utc=True)
                return pd.to_datetime(s, utc=True)
            t0, t1 = _ts(df["time"].iloc[0]), _ts(df["time"].iloc[exit_idx])
            n_settle = int(t1.value // (8 * 3600 * 10**9)) - int(t0.value // (8 * 3600 * 10**9))
            final_r -= n_settle * lv * funding_rate * (1 if long_ else -1)
        except Exception:
            pass

    final_r = max(final_r, -1.0)                         # 逐仓最多亏光
    min_r = max(min_r, -1.0)
    min_r = min(min_r, final_r)                          # 最终结果也算进最差，保证 最终 ≥ 最大损失

    # 返回值统一改成倍数（基准=1）：+20% => 1.2，-7% => 0.93
    maxLossLvR = round(1 + float(min_r), 6)
    maxPrftLvR = round(1 + float(max_r), 6)
    maxLossLvPsR = round(1 + pos * min_r, 6)
    maxPrftLvPsR = round(1 + pos * max_r, 6)
    endGetLvPsR = round(1 + pos * final_r, 6)             # 含杠杆、仓位、手续费、滑点、爆仓
    return maxLossLvR, maxPrftLvR, maxLossLvPsR, maxPrftLvPsR, endGetLvPsR



def analyse_oneSit_oneSwap(name, stpPrR, stpLsR, lv, pos,mholdT, nD, eLSAS,
                           eLSOIS, ELSASaELSOIS,LSA):
    """本函数分析单一情况下单个合约的表现
    Wv   : 波动窗口（close 日收益滚动天数）
      Wr   : eLSAR 的滚动百分位窗口
      Wq   : 阈值的历史分位窗口
      q    : 分位阈值（0.75 = 高于过去 Wq 日 75% 分位）
      Wz   : 仅 rule="N1" 使用：LSA 的 z 分窗口
    """
    # 获取合约k线
    df00 = swapDf_dict[name].copy()
    # print(df00)
    # 去掉最后一天
    df0 = df00[:-1].copy()
    #整理格式
    df0['close'] = df0['close'].astype(float)
    df0['open'] = df0['open'].astype(float)
    df0['high'] = df0['high'].astype(float)
    df0['low'] = df0['low'].astype(float)
    # 获取合约eLSA指标
    try:
        df0_eLSA = eLSADf_dict[name].copy()
        df0 = pd.merge(df0, df0_eLSA, how='left', on='time')
        del df0['longR'], df0['shortR']
        df0['eLSAR'] = df0['eLSA'] / df0['eLSA'].shift()  #可选
        # df0['eLSARR'] = df0['eLSAR'] / df0['eLSAR'].shift() #可选
    except:
        df0['eLSA'] = np.nan
    # 获取合约eLSOI指标
    try:
        df0_eLSOI = eLSOIDf_dict[name].copy()
        df0 = pd.merge(df0, df0_eLSOI, how='left', on='time')
        del df0['longR'], df0['shortR']
        df0['eLSOIR'] = df0['eLSOI'] / df0['eLSOI'].shift()  #可选
        df0['eLSOIRR'] = df0['eLSOIR'] / df0['eLSOIR'].shift()  # 可选
    except:
        df0['eLSOI'] = np.nan
    # 获取合约LSA指标
    try:
        df0_LSA = LSADf_dict[name].copy()
        df0 = pd.merge(df0, df0_LSA, how='left', on='time')
        del df0['longR'], df0['shortR']
        df0['LSAR'] = df0['LSA'] / df0['LSA'].shift()
    except:
        df0['LSA'] = np.nan
    df0['changeR'] = df0['close'] / df0['close'].shift(1)

    df0.to_csv(r'C:\Users\17720\Desktop\4h_study\data\test_{}.csv'.format(name))
    '''p2-买卖点的择时算法——————————————————————————————————————————————————————'''
    df0=df0.dropna()
    if len(df0) > 3 + nD:
        for index, row in df0.iloc[2:].iterrows():
            if df0.loc[index-2, 'eLSOI']<1 and df0.loc[index-1, 'eLSOI']>1:
                df0.loc[index, 'sig'] = 'long'
            if df0.loc[index-2, 'eLSOI']>1 and df0.loc[index-1, 'eLSOI']<1:
                df0.loc[index, 'sig'] = 'short'


    print(df0)



if __name__ == '__main__':
    Authorization = os.getenv("API_AUTHORIZATION", "")
    exchange = 'okx'
    bar = '4h'
    # corp_list=standard_filter_okxETFandCORP()
    swapDf_dict = standard_get_swapDf_dict_list({}, exchange, bar)
    eLSOIDf_dict = standard_get_eLSOIDf_dict_list({}, exchange, bar)
    eLSADf_dict = standard_get_eLSADf_dict_list({}, exchange, bar)
    LSADf_dict = standard_get_LSADf_dict_list({}, exchange, bar)
    analyse_oneSit_oneSwap('0G-USDT-SWAP', 10,
                           0,1,0.5, 10,3 ,0.7, 1.15,
                           1.6,10.2)
    # analyse_oneSit_allSwap('2025-01-01', '2026-01-01', 20000000, 2,10,
    #                        0,2,0.5, 10,15,
    #                        60,60,0.8, 60)
    # analyse_allSit_allSwap_someT('2025-01-01', '2027-01-01')
