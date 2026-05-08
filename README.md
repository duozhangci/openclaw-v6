# OpenClaw v6 - Relationship Decision API

> 🧠 Production-grade relationship decision engine — 关系决策引擎（稳定版）

## 架构概览

```
请求 → Pipeline → 记忆检索 → 关系分类 → 情绪分析 → 时机分析 → 风险评估 → 策略选择 → 消息生成
```

## 核心模块

| 模块 | 文件 | 功能 |
|------|------|------|
| 分类器 | `classifier.py` | 关系类型识别（伴侣/家人/密友/泛交/同事/专业/陌生） |
| 情绪 | `emotion.py` | 情绪基调分析（积极/中性/消极/波动/退缩） |
| 时机 | `timing.py` | 行动时机判断（主动/稳定/降温/回暖/冰封） |
| 风险 | `risk.py` | 风险评估（低/中/高/极高）+ 缓解建议 |
| 策略 | `policy.py` | 行动策略矩阵（发消息/等待/退让/直接联系） |
| 记忆 | `memory.py` | 上下文记忆检索与更新 |
| 消息 | `message.py` | 低压消息生成（模板化） |

## 关系类型

| 类型 | 亲密度 | 冲突容忍度 |
|------|--------|-----------|
| partner（伴侣） | 0.9 | 0.3 |
| family（家人） | 0.8 | 0.7 |
| close_friend（密友） | 0.7 | 0.5 |
| colleague（同事） | 0.3 | 0.4 |
| acquaintance（泛交） | 0.2 | 0.6 |
| professional（专业） | 0.1 | 0.8 |
| stranger（陌生） | 0.05 | 0.9 |

## 策略矩阵

风险等级 × 时机阶段 → 行动类型：

| | 主动期 | 稳定期 | 降温期 | 回暖期 | 冰封期 |
|---|---|---|---|---|---|
| 低风险 | MESSAGE | MESSAGE | MESSAGE | DIRECT_CALL | WAIT |
| 中风险 | MESSAGE | WAIT | WAIT | MESSAGE | BACK_OFF |
| 高风险 | WAIT | BACK_OFF | BACK_OFF | WAIT | BACK_OFF |
| 极高风险 | WAIT | WAIT | BACK_OFF | WAIT | BACK_OFF |

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动服务
uvicorn app.main:app --reload --port 8400

# 测试
curl -X POST http://localhost:8400/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user_001",
    "target_id": "target_001",
    "context": "我和女朋友最近吵架了，她不太理我"
  }'
```

## API 端点

| 方法 | 端点 | 说明 |
|------|------|------|
| POST | `/analyze` | 完整关系分析 |
| GET | `/health` | 服务健康检查 |
| GET | `/relationship-types` | 列出所有关系类型 |
| GET | `/risk-levels` | 列出所有风险等级 |

## 与 Memory Engine 对接

本项目可独立运行（使用本地 JSON 记忆），也可对接 [OpenClaw Memory Engine v3](https://github.com/duobao/openclaw-memory) 获得语义向量检索能力。

设置环境变量：
```bash
MEMORY_PATH=data/memory.json       # 本地记忆文件路径
VECTOR_DB_PATH=data/vector_db      # 向量数据库路径
```

## License

MIT