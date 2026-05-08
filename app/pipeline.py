"""OpenClaw v6 - Pipeline 核心逻辑"""

from app.classifier import classify_relationship
from app.emotion import analyze_emotion
from app.timing import analyze_timing
from app.risk import analyze_risk
from app.policy import select_policy
from app.memory import retrieve_memory
from app.message import generate_message


def run_pipeline(data: dict) -> dict:
    """
    关系决策主流程
    输入: 原始请求数据
    输出: 分析结果 + 决策 + 可选消息
    """
    # 1. 检索记忆上下文
    memory = retrieve_memory(data)

    # 2. 关系分类
    rtc = classify_relationship(data, memory)

    # 3. 情绪分析
    emotion = analyze_emotion(data, memory)

    # 4. 时机分析
    timing = analyze_timing(data, memory, rtc)

    # 5. 风险评估
    risk = analyze_risk(data, memory, rtc)

    # 6. 策略选择
    policy = select_policy(risk, timing, rtc)

    # 7. 消息生成（仅当策略为 MESSAGE 且风险不高时）
    message = None
    if policy["action"] == "MESSAGE" and risk["level"] != "high":
        message = generate_message(data, emotion, timing, policy)

    return {
        "relationship_type": rtc,
        "emotion": emotion,
        "timing": timing,
        "risk": risk,
        "policy": policy,
        "decision": policy,
        "message": message,
    }