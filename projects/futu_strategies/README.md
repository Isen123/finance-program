# Futu Strategies

Futu 股票与期权策略研究代码。

## Structure

```text
stock/
  long_line/                 # 长线策略
  super_up/                  # Super Up 策略
  super_up_sombrero/         # Super Up Sombrero 策略
  volatilityHedge_stratege/  # 波动率对冲
option/
  straddle_option/           # Straddle 期权策略
  weightPrice_stratege/      # 加权价格期权策略
basic_tools/                 # 基础工具
```

## Notes

- 需要安装 `futu-api` 并自行配置 Futu 账户/环境；
- 代码不保存真实账户、API Key 或 Cookie；
- 数据采集脚本可能需要本地行情目录或网络访问；
- 仅用于研究/学习，不构成投资建议。
