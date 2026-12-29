import os
import pandas as pd
import urllib3
from dateutil.relativedelta import relativedelta

urllib3.disable_warnings()
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 500)

'''
本策略为SNC1_analyse_v1和SNC2_analyse_v1的结合改进版，兼容二者功能
snc1:
规则：去除首日，首跌后做空（xxx个bar内首跌有效），持有xxx个bar，
猜想：添加大涨为前置条件，未盈利延长持有xxx日
snc2:
规则：开盘一定时间后普遍筛选做空
回测维度：买入时机，卖出时机（止盈率，止损率，最大持有时间），杠杆倍数，仓位比率，bar
snc3：
规则：买入时机可为固定某日、首跌、首个绿红组合等等，卖出条件可为止盈止损、固定bar等等
改进：
    1.首层结构固定为：判定是否买入——判定买卖时机——计算收益
    2.统一改为全仓逻辑
'''

