"""OpenClaw v6 - 风险评估"""

from app.models import RiskLevel, ActionType

# 风险因子权重
RISK_FACTORS = {
    "recent_conflict": 0.35,      # 近期冲突
    "ignored_messages": 0.25,      # 被忽视的消息数
    "withdrawal_signs": 0.20,      # 退缩迹象
    "negative_history": 0.15,     # 负面历史
    "urgency_mismatch": 0.05,     # 紧急度不匹配
}


def analyze_risk(data: dict, memory: dict, rtc: dict) -> dict:
    """
    风险评估
    综合关系类型、情绪、历史行为判断行动风险
    """
    scores = {}
    context = (data.get("context", "") + " " + (data.get("recent_interaction", "") or "")).lower()

    # 近期冲突分数
    scores["recent_conflict"] = _conflict_score(context, memory)

    # 被忽视的消息分数
    scores["ignored_messages"] = _ignored_score(memory)

    # 退缩迹象分数
    scores["withdrawal_signs"] = _withdrawal_score(context)

    # 负面历史分数
    scores["negative_history"] = _history_score(memory)

    # 紧急度不匹配分数
    scores["urgency_mismatch"] = _urgency_mismatch(data, rtc)

    # 加权总分
    total_risk = sum(
        scores[factor] * RISK_FACTORS[factor]
        for factor in RISK_FACTORS
    )

    # 确定风险等级
    level = _determine_level(total_risk)

    # 风险缓解建议
    mitigations = _mitigations(level, scores)

    return {
        "level": level.value,
        "total_score": round(total_risk, 3),
        "factors": scores,
        "mitigations": mitigations,
        "recommended_action": _recommended_action(level),
        "confidence": round(_risk_confidence(scores), 2),
    }


def _conflict_score(context: str, memory: dict) -> float:
    """冲突关键词匹配"""
    conflict_words = ["吵架", "分手", "冲突", "矛盾", "生气", "不理", "冷战"]
    score = sum(1 for w in conflict_words if w in context) / len(conflict_words)
    recent_conflicts = memory.get("recent_conflicts", 0)
    return min(score + recent_conflicts * 0.1, 1.0)


def _ignored_score(memory: dict) -> float:
    """被忽视消息数评分"""
    ignored = memory.get("ignored_count_3d", 0)
    if ignored > 5:
        return 1.0
    return ignored / 5.0


def _withdrawal_score(context: str) -> float:
    """退缩迹象评分"""
    withdrawal_words = ["不想说", "算了", "无所谓", "嗯", "哦", "别管我"]
    return min(sum(1 for w in withdrawal_words if w in context) / 3.0, 1.0)


def _history_score(memory: dict) -> float:
    """负面历史评分"""
    negative_ratio = memory.get("negative_ratio", 0.0)
    return min(negative_ratio, 1.0)


def _urgency_mismatch(data: dict, rtc: dict) -> float:
    """紧急度不匹配评分"""
    urgency = data.get("urgency") or 0.5
    intimacy = rtc.get("intimacy_score", 0.5)
    # 高紧急度 + 低亲密度 = 高风险
    mismatch = abs(urgency - intimacy) * urgency
    return min(mismatch, 1.0)


def _determine_level(total_risk: float) -> RiskLevel:
    """确定风险等级"""
    if total_risk < 0.2:
        return RiskLevel.LOW
    elif total_risk < 0.4:
        return RiskLevel.MEDIUM
    elif total_risk < 0.7:
        return RiskLevel.HIGH
    else:
        return RiskLevel.CRITICAL


def _mitigations(level: RiskLevel, scores: dict) -> list:
    """风险缓解建议"""
    mitigations = []
    if scores.get("recent_conflict", 0) > 0.5:
        mitigations.append("等待冲突冷却后再行动")
    if scores.get("ignored_messages", 0) > 0.5:
        mitigations.append("降低消息频率，给对方空间")
    if scores.get("withdrawal_signs", 0) > 0.5:
        mitigations.append("避免追问，用轻松话题试探")
    if level == RiskLevel.HIGH:
        mitigations.append("建议咨询信任的第三方调解")
    return mitigations


def _recommended_action(level: RiskLevel) -> str:
    """推荐行动"""
    actions = {
        RiskLevel.LOW: ActionType.MESSAGE.value,
        RiskLevel.MEDIUM: ActionType.WAIT.value,
        RiskLevel.HIGH: ActionType.BACK_OFF.value,
        RiskLevel.CRITICAL: ActionType.WAIT.value,
    }
    return actions[level]


def _risk_confidence(scores: dict) -> float:
    """风险判断置信度"""
    non_zero = sum(1 for v in scores.values() if v > 0)
    return min(non_zero / 3.0 + 0.3, 1.0)