# Data Samples

这里只放少量用于展示格式和研究过程的样本，不包含完整行情数据库、账户信息或交易记录。

## research_charts/

`projects/btc_strategies/research_charts/` 中包含早期套利/价差研究图表：

- `3th week/`、`4th week/`、`5th week/`
- `SPY-QQQ/`
- 按分钟/小时/日线等周期分类
- 共 41 张图片，展示不同合约组合、不同周期的价差/收益分析结果

这些图片用于展示研究过程，不代表当前可复现收益。

## lever_data/

`data_samples/lever_data/` 包含 55 个杠杆数据样例文件：

- `real/` 与 `simulate/`
- 不同币种/合约（如 BTC、ETH、LTC、ADA 等）
- 用于 `Max_lever_calculate.py`、`Lever_list_operate.py` 等杠杆计算脚本的输入格式示例

## 为什么不全量上传数据

完整数据量在 20GB 以上，不适合放进 Git 仓库；这里只保留：

- 数据格式样例；
- 研究图表；
- 用于说明数据结构的少量文件。

所有样本均为公开市场数据或研究输出，不含真实账户、密钥和个人信息。
