"""
shared/schemas/paper.py
논문 수집 및 전략 추출 스키마
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, Literal


class PaperFactorCondition(BaseModel):
    factor   : str
    operator : Literal["<", ">", "<=", ">=", "==", "top%", "bottom%"]
    value    : float
    unit     : Literal["ratio", "percent", "won", "rank"]


class PaperPerformance(BaseModel):
    return_type  : Literal["annual", "cumulative", "excess"]
    return_value : float
    benchmark    : Optional[str] = None
    sharpe       : Optional[float] = None
    max_drawdown : Optional[float] = None

    @validator("return_value")
    def reasonable_return(cls, v):
        if abs(v) > 200:
            raise ValueError(f"비상식적 수익률: {v}")
        return v


class PaperValidCondition(BaseModel):
    period  : Optional[str]  = None
    market  : Optional[str]  = None
    sectors : list[str]      = ["전체"]
    exclude : list[str]      = []


class ExtractedStrategy(BaseModel):
    """논문에서 추출된 투자 전략 단위"""
    name             : str
    conditions       : list[PaperFactorCondition]
    performance      : PaperPerformance
    valid_condition  : PaperValidCondition
    risk_notes       : list[str]        = []
    rebalancing      : Optional[str]    = None
    confidence       : Literal["high", "medium", "low"]
    source_sentences : list[str]        = []  # 근거 원문 (추적용)
    paper_id         : Optional[str]    = None
    paper_title      : Optional[str]    = None
    paper_year       : Optional[int]    = None


class PaperMeta(BaseModel):
    """논문 메타데이터"""
    paper_id : str
    title    : str
    year     : Optional[int]  = None
    authors  : list[str]      = []
    market   : str            = "한국"
    source   : str            = ""   # SSRN | KCI | arXiv
    url      : Optional[str]  = None
