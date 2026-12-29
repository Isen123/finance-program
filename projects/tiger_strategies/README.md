# Tiger Strategies

Tiger 期权、期货和股票策略研究代码。

## Structure

```text
option/
  company_option_cp_strategy/   # 公司期权 CP 策略
  option_hedge_strategy/        # 期权对冲策略
  spy_option_cp_strategy/       # SPY 期权 CP 策略
  weighPrice_strategy/          # 加权价格策略
  Option_strategies_basic_tools/
futures/
  CCI指标/
  Double_future_put/
  MA_Rake_Ratio/
  MA指标/
  Magic_nine/
  Momentum_breakthrough/
  Trading_Trends_of_Slope_Fitting/
stock/
  ...                           # 股票跟盘与数据过滤
basic_tools/
```

## Notes

- 需要安装 `tigeropen` 并自行配置 Tiger 账户/环境；
- 代码不保存真实密钥、Cookie 或账户信息；
- 数据采集脚本可能需要本地行情目录或网络访问；
- 仅用于研究/学习，不构成投资建议。
