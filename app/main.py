"""OpenClaw v6 - FastAPI 主入口"""

from fastapi import FastAPI
from app.pipeline import run_pipeline
from app.models import RequestModel, AnalyzeResponse

app = FastAPI(
    title="OpenClaw v6 API",
    description="Production-grade Relationship Decision Engine",
    version="6.0.0",
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "openclaw-v6"}


@app.post("/analyze", response_model=AnalyzeResponse)
def analyze(req: RequestModel) -> dict:
    """
    关系决策分析接口
    输入: 用户 ID、对方 ID、情境描述等
    输出: 关系类型、情绪、时机、风险、策略、可选消息
    """
    result = run_pipeline(req.dict())
    return result


@app.get("/relationship-types")
def list_relationship_types():
    """列出所有关系类型"""
    from app.models import RelationshipType
    return {"types": [t.value for t in RelationshipType]}


@app.get("/risk-levels")
def list_risk_levels():
    """列出所有风险等级"""
    from app.models import RiskLevel
    return {"levels": [l.value for l in RiskLevel]}