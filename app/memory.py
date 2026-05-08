"""OpenClaw v6 - 记忆检索（对接 Memory Engine）"""

import json
import os
from pathlib import Path

MEMORY_PATH = Path(os.getenv("MEMORY_PATH", "data/memory.json"))
VECTOR_DB_PATH = Path(os.getenv("VECTOR_DB_PATH", "data/vector_db"))


def retrieve_memory(data: dict) -> dict:
    """
    检索相关记忆
    1. 先从本地 JSON 记忆检索
    2. 可选：从 Vector Store 语义检索
    """
    memory = _load_local_memory()

    # 根据 user_id 和 target_id 过滤
    user_id = data.get("user_id", "")
    target_id = data.get("target_id", "")

    relevant = {}
    for key in ["relationship_type", "relationship_confidence", "last_emotion",
                 "emotion_trend", "interaction_count_7d", "hours_since_last_interaction",
                 "ignored_count_3d", "negative_ratio", "recent_conflicts"]:
        if key in memory:
            relevant[key] = memory[key]

    # 添加 user/target 特定记忆
    pair_key = f"{user_id}:{target_id}"
    if pair_key in memory.get("pairs", {}):
        relevant.update(memory["pairs"][pair_key])

    return relevant


def _load_local_memory() -> dict:
    """加载本地 JSON 记忆"""
    if MEMORY_PATH.exists():
        try:
            with open(MEMORY_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return _default_memory()


def _default_memory() -> dict:
    """默认记忆结构"""
    return {
        "relationship_type": None,
        "relationship_confidence": 0.0,
        "last_emotion": "neutral",
        "emotion_trend": "neutral",
        "interaction_count_7d": 0,
        "hours_since_last_interaction": 24,
        "ignored_count_3d": 0,
        "negative_ratio": 0.0,
        "recent_conflicts": 0,
        "pairs": {},
    }


def update_memory(data: dict, result: dict) -> dict:
    """更新记忆（学习循环）"""
    memory = _load_local_memory()

    # 更新全局记忆
    if result.get("relationship_type"):
        memory["relationship_type"] = result["relationship_type"].get("type")
        memory["relationship_confidence"] = result["relationship_type"].get("confidence", 0.5)

    if result.get("emotion"):
        memory["last_emotion"] = result["emotion"].get("primary", "neutral")
        memory["emotion_trend"] = result["emotion"].get("trend", "neutral")

    # 更新 pair 特定记忆
    user_id = data.get("user_id", "")
    target_id = data.get("target_id", "")
    pair_key = f"{user_id}:{target_id}"

    if pair_key not in memory["pairs"]:
        memory["pairs"][pair_key] = {}

    memory["pairs"][pair_key].update({
        "last_risk_level": result.get("risk", {}).get("level", "unknown"),
        "last_action": result.get("policy", {}).get("action", "unknown"),
        "last_updated": data.get("timestamp", ""),
    })

    # 持久化
    MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(MEMORY_PATH, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)

    return memory