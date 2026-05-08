import os
from weasyprint import HTML

# HTML content with CSS for professional ERD styling
html_content = """
<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <style>
        @page {
            size: A4 landscape;
            margin: 10mm;
            background-color: #1a1a1b;
        }
        body {
            font-family: 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif;
            color: #e8eaed;
            background-color: #1a1a1b;
            margin: 0;
            padding: 20px;
        }
        .header {
            text-align: center;
            border-bottom: 2px solid #3c4043;
            padding-bottom: 10px;
            margin-bottom: 30px;
        }
        .header h1 { color: #8ab4f8; margin: 0; font-size: 24pt; }
        .header p { color: #9aa0a6; margin: 5px 0 0; }

        .erd-container {
            position: relative;
            width: 100%;
            height: 600px;
        }

        /* Common Table Style */
        .table-box {
            position: absolute;
            width: 240px;
            background: #202124;
            border: 1px solid #3c4043;
            border-radius: 4px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.3);
            font-size: 9pt;
            overflow: hidden;
        }
        .table-header {
            padding: 8px;
            font-weight: bold;
            text-align: center;
            border-bottom: 1px solid #3c4043;
        }
        .row {
            display: block;
            padding: 4px 8px;
            border-bottom: 1px solid #2d2e31;
        }
        .row span.key { color: #f8ad34; font-weight: bold; margin-right: 5px; }
        .row span.type { color: #9aa0a6; float: right; font-size: 8pt; }
        
        /* Domain Colors */
        .market { border-top: 5px solid #4285f4; } /* Blue */
        .market .table-header { background: #174ea6; }
        
        .knowledge { border-top: 5px solid #34a853; } /* Green */
        .knowledge .table-header { background: #137333; }
        
        .user-logic { border-top: 5px solid #fbbc04; } /* Amber */
        .user-logic .table-header { background: #b06000; }

        /* Layout Positioning */
        /* Domain 1: Market Data */
        #t_market_ohlc { top: 20px; left: 20px; }
        #t_financials { top: 220px; left: 20px; }

        /* Domain 2: Knowledge Base */
        #t_reports { top: 20px; right: 20px; }
        #t_doc_chunks { top: 220px; right: 20px; }

        /* Domain 3: User & Strategy */
        #t_user { top: 20px; left: 400px; }
        #t_strategy { top: 180px; left: 400px; }
        #t_backtest { top: 400px; left: 280px; }
        #t_optimization { top: 400px; left: 540px; }

        .legend {
            position: absolute;
            bottom: -50px;
            left: 20px;
            display: flex;
            gap: 20px;
            font-size: 10pt;
        }
        .legend-item { display: flex; align-items: center; gap: 5px; }
        .dot { width: 12px; height: 12px; border-radius: 2px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>RAG Quant Optimization Platform - ERD v1.0</h1>
        <p>전략 최적화 및 RAG 지식 추적 중심의 데이터 모델링</p>
    </div>

    <div class="erd-container">
        <div class="table-box market" id="t_market_ohlc">
            <div class="table-header">Market_OHLC (일봉)</div>
            <div class="row"><span class="key">PK</span> stock_code <span class="type">VARCHAR</span></div>
            <div class="row"><span class="key">PK</span> date <span class="type">DATE</span></div>
            <div class="row">close_price <span class="type">DECIMAL</span></div>
            <div class="row">volume <span class="type">BIGINT</span></div>
            <div class="row">adj_factor (수정주가계수) <span class="type">FLOAT</span></div>
        </div>

        <div class="table-box market" id="t_financials">
            <div class="table-header">Financial_Factors (재무)</div>
            <div class="row"><span class="key">PK</span> stock_code <span class="type">VARCHAR</span></div>
            <div class="row"><span class="key">PK</span> period (분기) <span class="type">VARCHAR</span></div>
            <div class="row">per / pbr / roe <span class="type">FLOAT</span></div>
            <div class="row">rev_growth_yoy <span class="type">FLOAT</span></div>
            <div class="row">op_margin <span class="type">FLOAT</span></div>
        </div>

        <div class="table-box user-logic" id="t_user">
            <div class="table-header">User</div>
            <div class="row"><span class="key">PK</span> user_id <span class="type">INT</span></div>
            <div class="row">username <span class="type">VARCHAR</span></div>
            <div class="row">risk_appetite (투자성향) <span class="type">ENUM</span></div>
        </div>

        <div class="table-box user-logic" id="t_strategy">
            <div class="table-header">Quant_Strategy</div>
            <div class="row"><span class="key">PK</span> strategy_id <span class="type">INT</span></div>
            <div class="row"><span class="key">FK</span> user_id <span class="type">INT</span></div>
            <div class="row">raw_prompt (자연어) <span class="type">TEXT</span></div>
            <div class="row">logic_json (변환수식) <span class="type">JSONB</span></div>
            <div class="row">created_at <span class="type">TIMESTAMP</span></div>
        </div>

        <div class="table-box user-logic" id="t_backtest">
            <div class="table-header">Backtest_Result</div>
            <div class="row"><span class="key">PK</span> result_id <span class="type">INT</span></div>
            <div class="row"><span class="key">FK</span> strategy_id <span class="type">INT</span></div>
            <div class="row">cagr / mdd / sharpe <span class="type">FLOAT</span></div>
            <div class="row">trades_json (매매내역) <span class="type">JSONB</span></div>
        </div>

        <div class="table-box user-logic" id="t_optimization">
            <div class="table-header">AI_Optimization_Log</div>
            <div class="row"><span class="key">PK</span> opt_id <span class="type">INT</span></div>
            <div class="row"><span class="key">FK</span> strategy_id <span class="type">INT</span></div>
            <div class="row">factor_changes (수정비율) <span class="type">JSON</span></div>
            <div class="row">rag_reasoning (AI근거) <span class="type">TEXT</span></div>
            <div class="row"><span class="key">FK</span> source_doc_id <span class="type">INT</span></div>
        </div>

        <div class="table-box knowledge" id="t_reports">
            <div class="table-header">Knowledge_Source</div>
            <div class="row"><span class="key">PK</span> doc_id <span class="type">INT</span></div>
            <div class="row">title / author <span class="type">VARCHAR</span></div>
            <div class="row">publish_date <span class="type">DATE</span></div>
            <div class="row">source_type (리포트/논문) <span class="type">ENUM</span></div>
        </div>

        <div class="table-box knowledge" id="t_doc_chunks">
            <div class="table-header">Document_Chunks (RAG)</div>
            <div class="row"><span class="key">PK</span> chunk_id <span class="type">INT</span></div>
            <div class="row"><span class="key">FK</span> doc_id <span class="type">INT</span></div>
            <div class="row">vector_id (VectorDB연결) <span class="type">VARCHAR</span></div>
            <div class="row">content_text <span class="type">TEXT</span></div>
            <div class="row">page_number <span class="type">INT</span></div>
        </div>
    </div>

    <div class="legend">
        <div class="legend-item"><div class="dot" style="background:#4285f4;"></div>금융 시장 데이터 (CSV기반)</div>
        <div class="legend-item"><div class="dot" style="background:#fbbc04;"></div>유저 전략 및 AI 최적화 로그</div>
        <div class="legend-item"><div class="dot" style="background:#34a853;"></div>RAG 지식 베이스 (PDF/Web)</div>
    </div>
</body>
</html>
"""

# Generate PDF
output_path = "Quant_Platform_ERD_Specification.pdf"
HTML(string=html_content).write_pdf(output_path)