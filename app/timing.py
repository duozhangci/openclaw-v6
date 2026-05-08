"""OpenClaw v6 - 时机分析"""

from app.models import TimingPhase

# 时机判断规则
TIMING_RULES = {
    # (关系类型, 情绪) → 推荐时机
    ("partner", "positive"): TimingPhase.ACTIVE_ENGAGE,
    ("partner", "negative"): TimingPhase.COOLING,
    ("partner", "volatile"): TimingPhase.WAIT,
    ("partner", "withdrawn"): TimingPhase.RECOVERY,
    ("partner", "neutral"): TimingPhase.STABLE,
    ("close_friend", "positive"): TimingPhase.ACTIVE_ENGAGE,
    ("close_friend", "negative"): TimingPhase.COOLING,
    ("family", "positive"): TimingPhase.ACTIVE_ENGAGE,
    ("family", "negative"): TimingPhase.COOLING,
    ("colleague", "positive"): TimingPhase.STABLE,
    ("colleague", "negative"): TimingPhase.BACK_OFF,
    ("acquaintance", "positive"): TimingPhase.STABLE,
    ("acquaintance", "negative"): TimingPhase.FROZEN,
}


def analyze_timing(data: dict, memory: dict, rtc: dict) -> dict:
    """
    分析当前行动时机
    综合关系类型、情绪状态、历史互动频率
    """
    relationship = rtc.get("type", "stranger")
    emotion_primary = memory.get("last_emotion", "neutral")

    # 查表获取推荐时机
    key = (relationship, emotion_primary)
    recommended = TIMING_RULES.get(key, TimingPhase.STABLE)

    # 交互频率修正
    interaction_count = memory.get("interaction_count_7d", 0)
    frequency_modifier = _frequency_modifier(interaction_count)

    # 冷却时间计算
    last_interaction_hours = memory.get("hours_since_last_interaction", 24)
    cooldown_remaining = max(0, _cooldown_hours(rtc, recommended) - last_interaction_hours)

    return {
        "phase": recommended.value,
        "confidence": round(_timing_confidence(rtc, recommended), 2),
        "frequency_modifier": frequency_modifier,
        "cooldown_remaining_hours": round(cooldown_remaining, 1),
        "last_interaction_hours_ago": last_interaction_hours,
        "recommendation": _phase_recommendation(recommended),
    }


def _frequency_modifier(count_7d: int) -> float:
    """交互频率修正因子"""
    if count_7d > 20:
        return -0.3  # 太频繁，降权
    elif count_7d > 10:
        return 0.0   # 正常
    elif count_7d > 3:
        return 0.2   # 偏少，可以增加
    else:
        return 0.5   # 很少，强烈建议


def _cooldown_hours(rtc: dict, phase: TimingPhase) -> float:
    """推荐冷却时间（小时）"""
    cooldown_map = {
        TimingPhase.ACTIVE_ENGAGE: 1,
        TimingPhase.STABLE: 4,
        TimingPhase.COOLING: 24,
        TimingPhase.RECOVERY: 48,
        TimingPhase.FROZEN: 168,  # 一周
    }
    return cooldown_map.get(phase, 12)


def _timing_confidence(rtc: dict, phase: TimingPhase) -> float:
    """时机判断置信度"""
    rtc_confidence = rtc.get("confidence", 0.5)
    return min(rtc_confidence + 0.2, 1.0)


def _phase_recommendation(phase: TimingPhase) -> str:
    """时机建议文案"""
    recommendations = {
        TimingPhase.ACTIVE_ENGAGE: "现在是好时机，可以主动联系",
        TimingPhase.STABLE: "时机平稳，保持正常节奏即可",
        TimingPhase.COOLING: "对方可能需要空间，建议暂时等待",
        TimingPhase.RECOVERY: "关系正在回暖，可以轻轻试探",
        TimingPhase.FROZEN: "关系冰封，不建议主动行动",
    }
    return recommendations.get(phase, "保持观察")