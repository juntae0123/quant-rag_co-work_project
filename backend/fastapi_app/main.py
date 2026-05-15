from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import time
from datetime import datetime

# ---------------------------------------------------------
# [1] 의존성 및 컴포넌트 초기화 (Lifespan 관리)
# ---------------------------------------------------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    서버 시작(Start-up)과 종료(Shut-down) 시점의 이벤트를 관리합니다.
    기존의 @app.on_event("startup")을 대체하는 최신 FastAPI 표준입니다.
    """
    print("🚀 [Init] 07-pjt 서버 기동 시작...")
    
    # 1. OpenAI 클라이언트 초기화 (싱글톤 패턴으로 app.state에 저장)
    print("📦 [Init] OpenAI 클라이언트 로드 중...")
    # app.state.openai = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    
    # 2. ChromaDB 클라이언트 및 컬렉션 로드
    print("📦 [Init] ChromaDB 벡터 스토어 연결 중...")
    # app.state.chroma = chromadb.PersistentClient(path="./chroma_db")
    # app.state.collection = app.state.chroma.get_or_create_collection("paper_strategies")
    
    print("✅ [Init] 모든 컴포넌트 초기화 완료. 트래픽 수신 준비 끝.")
    yield  # --- 이 시점부터 서버가 요청을 받습니다 ---
    
    print("🛑 [Shutdown] 서버 종료 중. 리소스를 반환합니다...")
    # app.state.openai.close()
    print("✅ [Shutdown] 안전하게 종료되었습니다.")

# ---------------------------------------------------------
# [2] FastAPI 앱 인스턴스 생성
# ---------------------------------------------------------
app = FastAPI(
    title="07-pjt Quant AI Agent API",
    description="주린이를 위한 자연어 기반 RAG 퀀트 최적화 플랫폼",
    version="1.0.0",
    lifespan=lifespan
)

# ---------------------------------------------------------
# [3] 미들웨어 (CORS 및 로깅)
# ---------------------------------------------------------
# 프론트엔드(React/Vue)와의 통신을 위한 CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 실무 배포 시 ["http://localhost:3000"] 등으로 제한
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API 응답 속도(Latency) 측정 미들웨어
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = f"{process_time:.4f} sec"
    return response

# ---------------------------------------------------------
# [4] 라우터 등록 (Phase 1 ~ Phase 6 뼈대)
# ---------------------------------------------------------
# 향후 개발할 라우터들을 이곳에 연결합니다.
# from routers import recommend, backtest, rag
# app.include_router(rag.router, prefix="/ai/rag", tags=["RAG (Phase 2,3)"])
# app.include_router(recommend.router, prefix="/ai/recommend", tags=["Recommend (Phase 4,5)"])
# app.include_router(backtest.router, prefix="/backtest", tags=["Backtest (Phase 6)"])

# ---------------------------------------------------------
# [5] 헬스체크 및 스키마 연동 테스트 엔드포인트
# ---------------------------------------------------------
@app.get("/ai/health", tags=["System"])
async def health_check():
    """서버 및 주요 컴포넌트(DB, LLM)의 연결 상태를 확인합니다."""
    return {
        "status": "ok",
        "components": {
            "fastapi": "running",
            "openai": "initialized (mock)",
            "chromadb": "connected (mock)"
        },
        "timestamp": datetime.now().isoformat()
    }

# 🌟 아키텍트의 선물: 앞서 설계한 Single Source of Truth 스키마 연동 테스트
from shared.schemas.recommendation import RecommendationResult, WhyThisStock

@app.get("/test/schema", response_model=RecommendationResult, tags=["Test"])
async def test_schema():
    """
    공유 스키마(shared.schemas)가 FastAPI 응답으로 완벽하게 직렬화(JSON)되는지 테스트합니다.
    """
    return RecommendationResult(
        ticker="005930",
        name="삼성전자",
        recommendation_score=85.5,
        confidence_score=92.0,
        matched_strategies=["안전마진 확보 배당주", "F-Score 고득점"],
        why_this_stock=WhyThisStock(
            paper_basis="Piotroski F-Score 논문 기준 8점 획득",
            current_status="배당률 3%, PER 12 초과 달성",
            match_summary="거시경제 변동성 장세에 적합한 방어주입니다."
        ),
        match_results=[],
        risk_factors=["반도체 업황 사이클 둔화 우려"],
        simple_summary="탄탄한 펀더멘털로 초보자에게 가장 추천하는 종목입니다.",
        evidence=[],
        data_freshness_days=1,
    )
