"""OpenClaw v6 - 策略选择"""

from app.models import ActionType, RiskLevel, TimingPhase

# 策略矩阵: (风险等级, 时机阶段) → 行动
POLICY_MATRIX = {
    # 低风险
    (RiskLevel.LOW, TimingPhase.ACTIVE_ENGAGE): ActionType.MESSAGE,
    (RiskLevel.LOW, TimingPhase.STABLE): ActionType.MESSAGE,
    (RiskLevel.LOW, TimingPhase.COOLING): ActionType.MESSAGE,
    (RiskLevel.LOW, TimingPhase.RECOVERY): ActionType.DIRECT_CALL,
    (RiskLevel.LOW, TimingPhase.FROZEN): ActionType.WAIT,

    # 中风险
    (RiskLevel.MEDIUM, TimingPhase.ACTIVE_ENGAGE): ActionType.MESSAGE,
    (RiskLevel.MEDIUM, TimingPhase.STABLE): ActionType.WAIT,
    (RiskLevel.MEDIUM, TimingPhase.COOLING): ActionType.WAIT,
    (RiskLevel.MEDIUM, TimingPhase.RECOVERY): ActionType.MESSAGE,
    (RiskLevel.MEDIUM, TimingPhase.FROZEN): ActionType.BACK_OFF,

    # 高风险
    (RiskLevel.HIGH, TimingPhase.ACTIVE_ENGAGE): ActionType.WAIT,
    (RiskLevel.HIGH, TimingPhase.STABLE): ActionType.BACK_OFF,
    (RiskLevel.HIGH, TimingPhase.COOLING): ActionType.BACK_OFF,
    (RiskLevel.HIGH, TimingPhase.RECOVERY): ActionType.WAIT,
    (RiskLevel.HIGH, TimingPhase.FROZEN): ActionType.BACK_OFF,

    # 极高风险
    (RiskLevel.CRITICAL, TimingPhase.ACTIVE_ENGAGE): ActionType.WAIT,
    (RiskLevel.CRITICAL, TimingPhase.STABLE): ActionType.WAIT,
    (RiskLevel.CRITICAL, TimingPhase.COOLING): ActionType.BACK_OFF,
    (RiskLevel.CRITICAL, TimingPhase.RECOVERY): ActionType.WAIT,
    (RiskLevel.CRITICAL, TimingPhase.FROZEN): ActionType.BACK_OFF,
}


def select_policy(risk: dict, timing: dict, rtc: dict) -> dict:
    """
    根据风险、时机、关系类型选择行动策略
    """
    risk_level = RiskLevel(risk.get("level", "medium"))
    timing_phase = TimingPhase(timing.get("phase", "stable"))

    # 查策略矩阵
    action = POLICY_MATRIX.get((risk_level, timing_phase), ActionType.WAIT)

    # 关系亲密度修正
    intimacy = rtc.get("intimacy_score", 0.5)
    conflict_tolerance = rtc.get("conflict_tolerance", 0.5)

    # 高亲密度 + 高容忍 → 可以更积极
    if intimacy > 0.7 and conflict_tolerance > 0.5 and action == ActionType.WAIT:
        action = ActionType.MESSAGE

    # 低亲密度 + 低容忍 → 更保守
    if intimacy < 0.3 and conflict_tolerance < 0.4 and action == ActionType.MESSAGE:
        action = ActionType.WAIT

    return {
        "action": action.value,
        "reason": _action_reason(action, risk_level, timing_phase),
        "confidence": _policy_confidence(risk, timing),
        "alternatives": _alternatives(action, risk_level),
        "cooldown_hours": timing.get("cooldown_remaining_hours", 0),
    }


def _action_reason(action: ActionType, risk: RiskLevel, timing: TimingPhase) -> str:
    """生成行动理由"""
    reasons = {
        (ActionType.MESSAGE, RiskLevel.LOW): "当前风险低，适合主动联系",
        (ActionType.MESSAGE, RiskLevel.MEDIUM): "风险可控，可以尝试轻松话题",
        (ActionType.WAIT, RiskLevel.MEDIUM): "存在一定风险，建议等待更好时机",
        (ActionType.WAIT, RiskLevel.HIGH): "风险较高，暂缓行动更安全",
        (ActionType.BACK_OFF, RiskLevel.HIGH): "高风险情况，建议主动退让给对方空间",
        (ActionType.BACK_OFF, RiskLevel.CRITICAL): "极高风险，强烈建议退让",
        (ActionType.DIRECT_CALL, RiskLevel.LOW): "低风险+回暖期，适合直接联系",
    }
    return reasons.get((action, risk), f"基于当前{risk.value}风险和{timing.value}时机建议{action.value}")


def _policy_confidence(risk: dict, timing: dict) -> float:
    """策略置信度"""
    risk_conf = risk.get("confidence", 0.5)
    timing_conf = timing.get("confidence", 0.5)
    return round((risk_conf + timing_conf) / 2, 2)


def _alternatives(primary: ActionType, risk: RiskLevel) -> list:
    """备选行动"""
    all_actions = [a.value for a in ActionType]
    alternatives = [a for a in all_actions if a != primary.value][:2]
    return alternatives