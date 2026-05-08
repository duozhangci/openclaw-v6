"""OpenClaw v6 - 关系分类器"""

from app.models import RelationshipType

# 关系特征权重
RELATIONSHIP_INDICATORS = {
    RelationshipType.PARTNER: {
        "keywords": ["恋爱", "恋人", "男朋友", "女朋友", "老公", "老婆", "宝贝", "亲爱的"],
        "intimacy_score": 0.9,
        "conflict_tolerance": 0.3,
    },
    RelationshipType.FAMILY: {
        "keywords": ["妈妈", "爸爸", "哥哥", "姐姐", "弟弟", "妹妹", "家人", "亲戚"],
        "intimacy_score": 0.8,
        "conflict_tolerance": 0.7,
    },
    RelationshipType.CLOSE_FRIEND: {
        "keywords": ["闺蜜", "兄弟", "好朋友", "铁哥们", "死党"],
        "intimacy_score": 0.7,
        "conflict_tolerance": 0.5,
    },
    RelationshipType.COLLEAGUE: {
        "keywords": ["同事", "领导", "下属", "老板", "经理", "合作"],
        "intimacy_score": 0.3,
        "conflict_tolerance": 0.4,
    },
    RelationshipType.ACQUAINTANCE: {
        "keywords": ["认识", "见过", "不太熟", "一般朋友"],
        "intimacy_score": 0.2,
        "conflict_tolerance": 0.6,
    },
    RelationshipType.PROFESSIONAL: {
        "keywords": ["医生", "律师", "老师", "客户", "咨询师"],
        "intimacy_score": 0.1,
        "conflict_tolerance": 0.8,
    },
}


def classify_relationship(data: dict, memory: dict) -> dict:
    """
    分类关系类型
    优先使用记忆中的历史分类，其次从上下文推断
    """
    # 记忆中已有分类
    if memory.get("relationship_type"):
        rt = memory["relationship_type"]
        return {
            "type": rt,
            "confidence": memory.get("relationship_confidence", 0.8),
            "source": "memory",
            "intimacy_score": _get_intimacy(rt),
            "conflict_tolerance": _get_conflict_tolerance(rt),
        }

    # 从上下文关键词推断
    context = (data.get("context", "") + " " + data.get("recent_interaction", "")).lower()
    best_match = RelationshipType.STRANGER
    best_score = 0

    for rt, indicators in RELATIONSHIP_INDICATORS.items():
        score = sum(1 for kw in indicators["keywords"] if kw in context)
        if score > best_score:
            best_score = score
            best_match = rt

    confidence = min(best_score / 3.0, 1.0) if best_score > 0 else 0.3

    return {
        "type": best_match.value,
        "confidence": confidence,
        "source": "inferred",
        "intimacy_score": _get_intimacy(best_match.value),
        "conflict_tolerance": _get_conflict_tolerance(best_match.value),
    }


def _get_intimacy(relationship_type: str) -> float:
    rt = RelationshipType(relationship_type)
    return RELATIONSHIP_INDICATORS.get(rt, {}).get("intimacy_score", 0.1)


def _get_conflict_tolerance(relationship_type: str) -> float:
    rt = RelationshipType(relationship_type)
    return RELATIONSHIP_INDICATORS.get(rt, {}).get("conflict_tolerance", 0.5)