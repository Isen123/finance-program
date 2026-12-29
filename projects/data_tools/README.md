# Data Tools

公开数据采集与 API 工具。

## Structure

```text
spider/
  btc/       # 资金费率、合约数据采集
  stock/     # 股票/期权行情采集
  ...        # 公开 API 示例
okex/        # OKX API 工具
```

## Notes

- 仅采集公开市场数据；遵守目标网站/API 的频率限制与使用条款；
- 不采集个人隐私数据；
- 需要密钥的接口通过根目录 `.env.example` 配置；
- 部分采集脚本可能依赖历史页面结构，运行前需自行验证；
- 仅用于研究/学习。
