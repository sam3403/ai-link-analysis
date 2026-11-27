import json
from google import genai
from google.genai import types
from app.config import settings
from app.schemas import Analysis


class LLMServiceError(Exception):
    pass


async def analyze_site(url: str, extracted: dict) -> tuple[dict, Analysis]:
    if not settings.gemini_api_key:
        raise LLMServiceError(
            "GEMINI_API_KEY is not configured. Add it to your .env file."
        )

    client = genai.Client(
    api_key=settings.gemini_api_key,
    http_options=types.HttpOptions(api_version="v1beta")
)

    prompt = f"""
You are a careful website, marketing, competitor, and SEO analyst.

Analyze ONLY the provided website content for factual brand and service details.

Rules:
- Competitors and marketing ideas must be labeled as AI suggestions,
  not verified research.
- Do not invent search volumes, rankings, or metrics.
- If information is missing, state that it is not available.
- Clearly label inferences.
- Return a complete JSON response matching the required schema.
- Include exactly 5 target search queries.
- Include up to 5 services.
- Suggest at least 3 competitors when plausible.
- Search platforms must be chosen from Google Search, Facebook,
  Instagram, LinkedIn, and X (Twitter).

URL: {url}

Page title: {extracted.get('title', '')}

Meta description: {extracted.get('meta_description', '')}

Website content:
{extracted.get('content', '')}

Required output fields:

competitor_analysis:
- brand_overview
- business_category
- main_products_and_services
- competitors (name, overview, strengths, weaknesses_or_gaps,
  evidence_status)
- competitive_advantages
- positioning_opportunities

target_search_queries:
- query
- platforms
- intent
- business_relevance
- target_audience

seo_improvements:
- primary_keyword
- secondary_keywords
- long_tail_keywords
- recommended_title
- meta_description
- supporting_content

top_services:
- service_name
- description
- target_industry
- target_customer
- main_benefit
- inferred

target_audience:
- primary_audience
- secondary_audience
- industries
- business_types
- customer_profiles
- geographical_focus
- customer_needs_and_challenges
- interests
- recommended_marketing_segments
"""

    try:
        response = await client.aio.models.generate_content(
            model=settings.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=Analysis,
                temperature=0.3,
            ),
        )

        raw = response.text

        if not raw:
            raise LLMServiceError("The AI returned an empty response.")

        parsed = json.loads(raw)
        validated = Analysis.model_validate(parsed)

        return parsed, validated

    except LLMServiceError:
        raise

    except Exception as exc:
        raise LLMServiceError(f"AI analysis failed: {exc}") from exc