# 电商运营数据分析 Agent

基于 Python + 大模型工具调用的电商运营数据分析助手，支持 Excel / CSV 文件，用自然语言完成 GMV、客单价、渠道分析等常见运营分析。

## 功能

- 加载 `.xlsx` / `.xls` / `.csv` 文件（支持多 Sheet）
- 自动识别常见电商字段（订单号、实付金额、渠道、SKU 等）
- 预置电商指标：`gmv`、`order_count`、`aov`、`units_sold`、`refund_rate`、`roas`、`conversion_rate`
- 结构化分组聚合查询
- 导出分析结果为 Excel
- CLI 命令行 + Gradio 网页两种使用方式

## 快速开始

### 1. 安装依赖

```bash
cd ecommerce-data-agent
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
copy .env.example .env
```

编辑 `.env`：

```env
OPENAI_API_KEY=sk-your-key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o-mini
```

支持任何 OpenAI 兼容 API（DeepSeek、通义、Azure OpenAI 等），修改 `OPENAI_BASE_URL` 和 `MODEL_NAME` 即可。

### 3. 命令行使用

```bash
# 交互模式
python main.py

# 预加载文件
python main.py -f sample_data/orders_sample.csv

# 单次提问
python main.py -f sample_data/orders_sample.csv -q "各渠道的 GMV 和客单价分别是多少？"
```

### 4. 网页界面

```bash
python app.py
```

浏览器打开提示的本地地址，上传文件后提问。

## 示例问题

- 「这份表有哪些字段？金额列是哪个？」
- 「各渠道的 GMV、订单数、客单价是多少？」
- 「按类目汇总销售额，按 GMV 降序排列」
- 「天猫店的 TOP 5 SKU 销售额」
- 「把渠道分析结果导出 Excel」

## 项目结构

```
ecommerce-data-agent/
├── main.py              # CLI 入口
├── app.py               # Gradio 网页
├── requirements.txt
├── sample_data/         # 示例数据
└── src/
    ├── agent.py         # Agent 主循环（工具调用）
    ├── llm.py           # 大模型客户端
    ├── prompts.py       # 系统提示词
    ├── session.py       # 会话与 DataFrame 缓存
    └── tools/
        ├── file_loader.py   # 文件加载
        ├── metrics.py       # 电商指标
        ├── query.py         # 聚合查询
        ├── export.py        # 导出
        └── registry.py      # 工具注册
```

## 扩展建议

1. **平台模板库**：在 `src/tools/file_loader.py` 的 `COLUMN_ALIASES` 中增加各平台导出表的列名映射
2. **更多指标**：在 `src/tools/metrics.py` 的 `METRIC_DEFINITIONS` 中扩展
3. **权限与审计**：加用户认证、分析日志
4. **定时报表**：用 cron + `main.py -q` 做日报推送

## 注意事项

- 分析在本地执行，数据不上传第三方（仅对话和工具结果发给 LLM API）
- 大文件建议先抽样或按维度聚合后再解读
- 涉及补货、停投等决策建议需人工确认
