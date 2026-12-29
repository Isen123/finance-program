import pandas as pd

# 基础设置
pd.set_option('expand_frame_repr', False)
pd.set_option('display.max_rows', 350)

# 静态变量
QQQ_high = 408.71  # 纳指最高
share_cost = 45.81  # 成本价
share_num = 8  # 持仓量

# 动态变量
QQQ_last = 269.75  # 纳指昨收
TQQQ_last = 18.27  # 三倍纳指昨收
asset = 276  # 资产

df = pd.DataFrame([[0.15, 50], [0.2, 60], [0.25, 70], [0.3, 80], [0.35, 90], [0.4, 100],
                   [0.5, 120], [0.7, 150], [0.8, 200]], columns=['drop', 'percent'])
df['QQQ_price'] = QQQ_high * (1 - df['drop'])
df['QQQ_target_percent'] = (df['QQQ_price'] - QQQ_last) / QQQ_last
df['TQQQ_target'] = TQQQ_last * (1 + 3 * df['QQQ_target_percent'])
df['share_value'] = df['TQQQ_target'] * share_num
df['new_asset'] = asset - share_cost * share_num + df['share_value']
df['new_percent'] = df['share_value'] / df['new_asset']
df['target_invest'] = (df['percent'] / 100 - df['new_percent']) * df['new_asset']

del df['QQQ_price']
del df['QQQ_target_percent']
del df['new_asset']

print(df)
