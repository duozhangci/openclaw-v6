"""OpenClaw v6 - 消息生成"""

# 消息模板（低压风格）
MESSAGE_TEMPLATES = {
    "casual_check_in": [
        "嘿，最近怎么样？",
        "突然想到你，就来看看～",
        "今天有什么有趣的事吗？",
        "好久没聊了，最近还好吗？",
    ],
    "light_share": [
        "看到一个好笑的东西，想到了你 😄",
        "今天天气不错，适合出去走走",
        "刚发现一个不错的餐厅，下次试试？",
        "分享一首最近单曲循环的歌 🎵",
    ],
    "caring_question": [
        "忙完了吗？别忘了休息",
        "最近压力大吗？要不要聊聊",
        "今天有好好吃饭吗？",
        "看你最近挺忙的，注意身体哦",
    ],
    "recovery_probe": [
        "好久不见，最近还好吗？",
        "不知道你还记不记得我 😅",
        "最近生活怎么样？",
        "嗯...就是想问一下你好不好",
    ],
    "professional_friendly": [
        "那件事后来怎么样了？",
        "最近项目还顺利吗？",
        "有需要帮忙的地方随时说",
        "辛苦了，注意休息",
    ],
}


def generate_message(data: dict, emotion: dict, timing: dict, policy: dict) -> str:
    """
    生成低压消息
    根据情绪、时机、策略选择合适的消息模板
    """
    emotion_primary = emotion.get("primary", "neutral")
    timing_phase = timing.get("phase", "stable")
    relationship = data.get("context", "")

    # 选择模板类别
    category = _select_category(emotion_primary, timing_phase, relationship)

    # 从模板中选择
    import random
    templates = MESSAGE_TEMPLATES.get(category, MESSAGE_TEMPLATES["casual_check_in"])
    message = random.choice(templates)

    return message


def _select_category(emotion: str, timing_phase: str, context: str) -> str:
    """根据情绪和时机选择模板类别"""
    if timing_phase == "recovery":
        return "recovery_probe"
    elif emotion in ("negative", "volatile"):
        return "caring_question"
    elif "同事" in context or "领导" in context or "工作" in context:
        return "professional_friendly"
    elif emotion == "positive":
        return "light_share"
    else:
        return "casual_check_in"