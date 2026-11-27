
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin

from app.config import settings
from app.utils.validators import validate_public_url, URLValidationError


class WebsiteFetchError(Exception):
    pass


async def extract_website(url: str) -> dict:
    try:
        safe_url = validate_public_url(url)
    except URLValidationError as exc:
        raise WebsiteFetchError(str(exc)) from exc

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; AI-Link-Analysis/1.0)"
    }

    redirect_codes = {301, 302, 303, 307, 308}
    max_redirects = 5

    try:
        async with httpx.AsyncClient(
            timeout=settings.request_timeout_seconds,
            follow_redirects=False,
            headers=headers
        ) as client:

            current_url = safe_url

            for _ in range(max_redirects + 1):
                # Validate every destination before requesting it.
                try:
                    current_url = validate_public_url(current_url)
                except URLValidationError as exc:
                    raise WebsiteFetchError(
                        f"Unsafe redirect destination: {exc}"
                    ) from exc

                response = await client.get(current_url)

                if response.status_code in redirect_codes:
                    location = response.headers.get("location")

                    if not location:
                        raise WebsiteFetchError(
                            "Website returned a redirect without a destination."
                        )

                    current_url = urljoin(str(response.url), location)
                    continue

                break
            else:
                raise WebsiteFetchError(
                    "Too many redirects from the website."
                )

    except WebsiteFetchError:
        raise
    except httpx.TimeoutException as exc:
        raise WebsiteFetchError(
            "The website request timed out."
        ) from exc
    except httpx.RequestError as exc:
        raise WebsiteFetchError(
            "Could not connect to the website."
        ) from exc

    if response.status_code >= 400:
        raise WebsiteFetchError(
            f"Website returned HTTP {response.status_code}."
        )

    content_type = response.headers.get("content-type", "")

    if "html" not in content_type.lower() and "text/" not in content_type.lower():
        raise WebsiteFetchError(
            "The URL did not return an HTML or text page."
        )

    soup = BeautifulSoup(response.text, "html.parser")

    for element in soup(
        ["script", "style", "noscript", "svg", "iframe"]
    ):
        element.decompose()

    title = soup.title.get_text(" ", strip=True) if soup.title else ""

    meta_description = ""
    meta = soup.find("meta", attrs={"name": "description"})

    if meta and meta.get("content"):
        meta_description = meta["content"].strip()

    text = " ".join(soup.stripped_strings)
    text = text[:settings.max_website_chars]

    if len(text.strip()) < 80:
        raise WebsiteFetchError(
            "Not enough readable text was found on the page to analyze."
        )

    return {
        "title": title,
        "meta_description": meta_description,
        "content": text,
        "final_url": str(response.url)
    }
