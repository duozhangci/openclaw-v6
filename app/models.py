"""OpenClaw v6 - 数据模型"""

from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class RelationshipType(str, Enum):
    """关系类型分类"""
    PARTNER = "partner"          # 伴侣/恋人
    FAMILY = "family"            # 家人
    CLOSE_FRIEND = "close_friend" # 密友
    ACQUAINTANCE = "acquaintance" # 泛交
    COLLEAGUE = "colleague"      # 同事
    PROFESSIONAL = "professional" # 专业关系（医患/师生等）
    STRANGER = "stranger"         # 陌生人


class RiskLevel(str, Enum):
    """风险等级"""
    LOW = "low"           # 低风险，可自由行动
    MEDIUM = "medium"     # 中风险，谨慎行动
    HIGH = "high"         # 高风险，不建议行动
    CRITICAL = "critical" # 极高风险，禁止行动


class EmotionTone(str, Enum):
    """情绪基调"""
    POSITIVE = "positive"     # 积极
    NEUTRAL = "neutral"       # 中性
    NEGATIVE = "negative"     # 消极
    VOLATILE = "volatile"     # 波动/不稳定
    WITHDRAWN = "withdrawn"   # 退缩/疏远


class TimingPhase(str, Enum):
    """时机阶段"""
    ACTIVE_ENGAGE = "active_engage"       # 主动接触期
    STABLE = "stable"                      # 稳定期
    COOLING = "cooling"                    # 降温期
    RECOVERY = "recovery"                  # 回暖期
    FROZEN = "frozen"                      # 冰封期


class ActionType(str, Enum):
    """行动类型"""
    MESSAGE = "MESSAGE"         # 发消息
    WAIT = "WAIT"               # 等待
    BACK_OFF = "BACK_OFF"       # 退让
    DIRECT_CALL = "DIRECT_CALL" # 直接联系
    GIFT = "GIFT"               # 送礼/表示关心
    GROUP_EVENT = "GROUP_EVENT" # 群体活动


class RequestModel(BaseModel):
    """分析请求模型"""
    user_id: str = Field(..., description="用户 ID")
    target_id: str = Field(..., description="对方 ID")
    context: str = Field(..., description="当前情境描述")
    recent_interaction: Optional[str] = Field(None, description="最近互动摘要")
    emotion_hint: Optional[str] = Field(None, description="情绪提示")
    urgency: Optional[float] = Field(None, ge=0, le=1, description="紧急程度")


class AnalyzeResponse(BaseModel):
    """分析响应模型"""
    relationship_type: RelationshipType
    emotion: dict
    timing: dict
    risk: dict
    policy: dict
    decision: dict
    message: Optional[str] = None