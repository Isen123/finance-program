from Hedge_Arbitrage.lever_data.Lever_list_operate import lever_list_operates


def real_max(lever_grade, id_pair, usdt_result, price, flag):
    short_instid, long_instid = id_pair[0], id_pair[1]
    short_id = short_instid.split('-', 3)
    if short_id[2] == 'SWAP':
        pass
    else:
        short_id[2] = 'FUTURES'
    long_id = long_instid.split('-', 3)
    if long_id[2] == 'SWAP':
        pass
    else:
        long_id[2] = 'FUTURES'
    df_short = lever_list_operates(flag, '{}-{}-{}'.format(short_id[0], short_id[1], short_id[2]))
    df_long = lever_list_operates(flag, '{}-{}-{}'.format(long_id[0], long_id[1], long_id[2]))
    maxLeverage = int(float(df_short.iloc[lever_grade]['maxLeverage']))
    # 计算短期真实最大量
    short_limit_max = int(df_short.iloc[lever_grade]['maxAmount'])
    short_caculate_max = int(maxLeverage * usdt_result / price)
    short_real_max = min(short_caculate_max, short_limit_max)
    # 计算长期真实最大量
    long_limit_max = int(df_long.iloc[lever_grade]['maxAmount'])
    long_caculate_max = int(maxLeverage * usdt_result / price)
    long_real_max = min(long_caculate_max, long_limit_max)
    print('档位{}-{}倍——短期限量:{}张  短期计算:{}张  短期实际:{}张'.format(lever_grade, maxLeverage, short_limit_max, short_caculate_max,
                                                          short_real_max))
    print('档位{}-{}倍——长期限量:{}张  长期计算:{}张  长期实际:{}张'.format(lever_grade, maxLeverage, long_limit_max, long_caculate_max,
                                                          long_real_max))
    return short_real_max, long_real_max, maxLeverage


def max_result(id_pair, usdt_result, price, flag):
    lever_grade = 0
    short_real_max, long_real_max, lever = real_max(lever_grade, id_pair, usdt_result, price, flag)
    while True:
        lever_grade += 1
        short_real_max2, long_real_max2, lever = real_max(lever_grade, id_pair, usdt_result, price, flag)
        if short_real_max < short_real_max2 and long_real_max < long_real_max2:
            short_real_max = long_real_max2
            long_real_max = long_real_max2
            continue
        else:
            print('最终档位：')
            short_real_max2, long_real_max2, lever = real_max(lever_grade - 1, id_pair, usdt_result, price, flag)
            break
    return min(short_real_max2, long_real_max2), lever


if __name__ == '__main__':
    price = 212.7
    usdt_result = 9800
    instid_pair = ['ETH-USDT-SWAP', 'ETH-USDT-210416', 0.01, -0.01, 0, 0, 100, 10, 6, 0.01, 100]
    a = max_result(instid_pair, usdt_result, price, '2')
    print(a)
