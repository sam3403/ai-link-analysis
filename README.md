# AI-Powered Website Link Analysis API

A FastAPI service that accepts a public website URL, extracts readable page content, and uses Gemini to produce structured business, competitor, search-query, SEO, service, and target-audience insights.

## 🚀 Live Demo

- **Live API:** https://ai-link-analysis-ub0q.onrender.com
- **Swagger Documentation:** https://ai-link-analysis-ub0q.onrender.com/docs
- **GitHub Repository:** https://github.com/sam3403/ai-link-analysis

The API is deployed on Render and can be tested directly through the interactive Swagger documentation. The free instance may spin down after inactivity, so the first request can take longer to respond.

## 📸 Screenshots

### Successful API Analysis

![Successful API response](screenshots/api-success.png)

### Automated URL Validation Tests

![Five URL validation tests passed](screenshots/tests-passed.png)

## Features
- `POST /link-analysis` accepts a website URL.
- Extracts title, meta description, and readable text with BeautifulSoup.
- Uses Gemini to produce validated JSON for five analysis sections.
- Basic URL safety checks to reject localhost/private/reserved targets and validate redirect destinations.
- Swagger UI available at `/docs`.
- No search volume or ranking metrics are fabricated. Competitors are marked as AI suggestions and are not independently verified.

## Setup

### 1. Clone and enter the repository
```bash
git clone https://github.com/sam3403/ai-link-analysis.git
cd ai-link-analysis
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS/Linux:**
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Gemini

Copy `.env.example` to `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key
GEMINI_MODEL=gemini-2.5-flash
```

Never commit `.env` or expose your API key.

### 5. Run
```bash
uvicorn app.main:app --host 0.0.0.0 --port 4000 --reload
```

Open http://localhost:4000/docs

## Request

`POST /link-analysis`

```json
{
  "url": "https://example.com"
}
```

## Response sections
- `competitor_analysis`: overview, category, products/services, competitor suggestions, advantages, positioning opportunities.
- `target_search_queries`: five search-query ideas with platform, intent, business relevance and audience.
- `seo_improvements`: keyword ideas, SEO title, meta description and supporting content.
- `top_services`: service details and target segments.
- `target_audience`: audience profiles, industries, needs, interests and segments.

## Notes / limitations
- Competitor suggestions are AI-generated and should be verified independently.
- Search-volume/ranking metrics are not included because no keyword-data API is connected.
- This version analyzes one accessible page, not a full website crawl.
- The API follows a limited number of redirects while validating destination URLs to reduce SSRF risks.
- URL checks are a basic SSRF defense. Production deployments should add network-level egress controls, DNS-rebinding defenses, content-size limits, rate limiting, and stronger redirect validation.
- Model prices and response time depend on current provider pricing, request size, and service load; verify current prices before publishing any cost comparison. This repo does not claim benchmarked latency.

## Suggested deployment

Deploy as a Python web service. Set `GEMINI_API_KEY` and (optionally) `GEMINI_MODEL` in the host's environment variables.

Start command:
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

## Example curl

```bash
curl -X POST "http://localhost:4000/link-analysis" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```
