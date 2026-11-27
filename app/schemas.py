from pydantic import BaseModel, Field, HttpUrl
from typing import List



class LinkAnalysisRequest(BaseModel):
    url: HttpUrl



class Competitor(BaseModel):
    name: str
    overview: str
    strengths: List[str] = Field(default_factory=list)
    weaknesses_or_gaps: List[str] = Field(default_factory=list)
    evidence_status: str = "AI suggestion; not independently verified"


class SearchQuery(BaseModel):
    query: str
    platforms: List[str]
    intent: str
    business_relevance: str
    target_audience: str


class SEOImprovements(BaseModel):
    primary_keyword: str
    secondary_keywords: List[str]
    long_tail_keywords: List[str]
    recommended_title: str
    meta_description: str
    supporting_content: List[str]


class ServiceItem(BaseModel):
    service_name: str
    description: str
    target_industry: str
    target_customer: str
    main_benefit: str
    inferred: bool = False


class TargetAudience(BaseModel):
    primary_audience: List[str]
    secondary_audience: List[str]
    industries: List[str]
    business_types: List[str]
    customer_profiles: List[str]
    geographical_focus: str
    customer_needs_and_challenges: List[str]
    interests: List[str]
    recommended_marketing_segments: List[str]


class CompetitorAnalysis(BaseModel):
    brand_overview: str
    business_category: str
    main_products_and_services: List[str]
    competitors: List[Competitor]
    competitive_advantages: List[str]
    positioning_opportunities: List[str]


class Analysis(BaseModel):
    competitor_analysis: CompetitorAnalysis
    target_search_queries: List[SearchQuery]
    seo_improvements: SEOImprovements
    top_services: List[ServiceItem]
    target_audience: TargetAudience


class LinkAnalysisResponse(BaseModel):
    success: bool
    website: str
    brand: dict
    analysis: Analysis
