"""OpenClaw v6 - 情绪分析"""

from app.models import EmotionTone

# 情绪关键词映射
EMOTION_KEYWORDS = {
    EmotionTone.POSITIVE: ["开心", "高兴", "谢谢", "喜欢", "爱你", "棒", "好的", "😊", "❤️", "哈哈"],
    EmotionTone.NEGATIVE: ["生气", "烦", "讨厌", "滚", "不想", "分手", "别烦我", "算了", "无语"],
    EmotionTone.VOLATILE: ["为什么", "到底", "你总是", "每次都", "又来了", "能不能", "真的吗"],
    EmotionTone.WITHDRAWN: ["嗯", "哦", "随便", "无所谓", "不想说", "没事", "算了"],
}


def analyze_emotion(data: dict, memory: dict) -> dict:
    """
    分析当前情绪状态
    综合上下文关键词 + 历史情绪趋势
    """
    context = (data.get("context", "") + " " + (data.get("recent_interaction", "") or "")).lower()

    # 关键词匹配
    scores = {}
    for tone, keywords in EMOTION_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in context)
        scores[tone.value] = score

    # 取最高分
    if max(scores.values(), default=0) > 0:
        primary = max(scores, key=scores.get)
        confidence = scores[primary] / max(sum(scores.values()), 1)
    else:
        primary = EmotionTone.NEUTRAL.value
        confidence = 0.5

    # 结合记忆中的情绪趋势
    emotion_trend = memory.get("emotion_trend", "neutral")
    if emotion_trend != "neutral" and confidence < 0.6:
        primary = emotion_trend
        confidence = 0.55

    return {
        "primary": primary,
        "confidence": round(confidence, 2),
        "scores": scores,
        "trend": emotion_trend,
        "intensity": _calculate_intensity(scores),
    }


def _calculate_intensity(scores: dict) -> float:
    """计算情绪强度 0-1"""
    total = sum(scores.values())
    if total == 0:
        return 0.3
    max_score = max(scores.values())
    return min(max_score / max(total, 3), 1.0)