import pandas as pd


df1 = pd.DataFrame({'A': [1, 2, 3], 'B': [4, 5, 6]})
df2 = pd.DataFrame({'A': [7, 8], 'B': [9, 10]})

# 指定要插入的行的索引
index_to_insert = 1

# 从df1中取出行
row_to_insert = df1.iloc[index_to_insert]

# 将这行插入df2
df2 = df2.append(row_to_insert, ignore_index=True)

print(df2)