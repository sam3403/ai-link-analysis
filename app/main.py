from fastapi import FastAPI, HTTPException
from app.schemas import LinkAnalysisRequest, LinkAnalysisResponse
from app.services.website_extractor import extract_website, WebsiteFetchError
from app.services.llm_service import analyze_site, LLMServiceError



app = FastAPI(
    title="AI-Powered Website Link Analysis API",
    description="Analyze website content for competitor, search-query, SEO, service, and target-audience insights.",
    version="1.0.0",
)


@app.get("/")
async def root():
    return {"message": "AI Link Analysis API is running", "docs": "/docs", "endpoint": "POST /link-analysis"}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/link-analysis", response_model=LinkAnalysisResponse)
async def link_analysis(payload: LinkAnalysisRequest):
    url = str(payload.url)
    try:
        website = await extract_website(url)
        parsed, validated = await analyze_site(url, website)
    except WebsiteFetchError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


    competitor_data = parsed.get("competitor_analysis", {})
    brand_name = "Unknown brand"
    # Infer a likely brand label from the page title; the analysis summary remains content-grounded.
    if website.get("title"):
        brand_name = website["title"][:120]
    return LinkAnalysisResponse(
        success=True,
        website=website.get("final_url", url),
        brand={
            "name": brand_name,
            "category": competitor_data.get("business_category", "Not identified"),
            "summary": competitor_data.get("brand_overview", ""),
        },
        analysis=validated,
    )
