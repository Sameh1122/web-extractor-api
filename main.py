"""
Universal Web Scraping, Markdown & Contact Extractor API
Ready for RapidAPI Marketplace deployment
"""
import os
import re
from typing import Dict, List, Optional
import requests
from bs4 import BeautifulSoup
from fastapi import FastAPI, HTTPException, Header, Request, status
from markdownify import markdownify as md
from pydantic import BaseModel, HttpUrl

app = FastAPI(
    title="Universal Web Scraper & Markdown Extractor API",
    description="Extract clean Markdown, OpenGraph metadata, and contact details from any web URL.",
    version="1.0.0"
)

# Optional: set this in environment variables once connected to RapidAPI
RAPIDAPI_PROXY_SECRET = os.getenv("RAPIDAPI_PROXY_SECRET", "")

class ScrapeRequest(BaseModel):
    url: HttpUrl
    include_markdown: bool = True
    include_contacts: bool = True
    timeout_seconds: int = 10

class ScrapeResponse(BaseModel):
    url: str
    status_code: int
    title: str
    description: str
    canonical_url: Optional[str] = None
    emails: List[str] = []
    social_links: Dict[str, str] = {}
    markdown_content: Optional[str] = None

def get_headers():
    return {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5"
    }

def extract_socials_and_emails(soup: BeautifulSoup, text: str) -> tuple[List[str], Dict[str, str]]:
    # Regex for emails
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    emails = list(set(re.findall(email_pattern, text)))
    # Exclude common image/font false positives
    emails = [e for e in emails if not e.endswith(('.png', '.jpg', '.jpeg', '.svg', '.gif', '.webp'))]

    # Extract social media links
    social_patterns = {
        "twitter": r'https?://(?:www\.)?(?:twitter\.com|x\.com)/[A-Za-z0-9_]+',
        "linkedin": r'https?://(?:www\.)?linkedin\.com/(?:company|in)/[A-Za-z0-9_-]+',
        "github": r'https?://(?:www\.)?github\.com/[A-Za-z0-9_-]+',
        "youtube": r'https?://(?:www\.)?youtube\.com/(?:c|channel|user|@)[A-Za-z0-9_-]+'
    }

    found_socials = {}
    for a in soup.find_all('a', href=True):
        href = a['href']
        for network, pattern in social_patterns.items():
            if network not in found_socials and re.match(pattern, href):
                found_socials[network] = href

    return emails, found_socials

@app.get("/")
def health_check():
    return {
        "status": "online",
        "service": "Universal Web Scraper & Markdown Extractor API",
        "version": "1.0.0"
    }

@app.post("/v1/extract", response_model=ScrapeResponse)
def extract_web_content(
    payload: ScrapeRequest,
    x_rapidapi_proxy_secret: Optional[str] = Header(None)
):
    # Security check: If a proxy secret is configured, ensure request came through RapidAPI
    if RAPIDAPI_PROXY_SECRET and x_rapidapi_proxy_secret != RAPIDAPI_PROXY_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Unauthorized: Request must be routed through RapidAPI."
        )

    url_str = str(payload.url)
    try:
        response = requests.get(
            url_str,
            headers=get_headers(),
            timeout=payload.timeout_seconds
        )
    except requests.RequestException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to fetch URL: {str(e)}"
        )

    soup = BeautifulSoup(response.text, "html.parser")

    # Clean unwanted tags (scripts, styles, ads)
    for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
        tag.decompose()

    # Metadata extraction
    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    desc_meta = soup.find("meta", attrs={"name": "description"}) or soup.find("meta", attrs={"property": "og:description"})
    description = desc_meta["content"].strip() if desc_meta and desc_meta.get("content") else ""

    canonical_tag = soup.find("link", attrs={"rel": "canonical"})
    canonical_url = canonical_tag["href"] if canonical_tag and canonical_tag.get("href") else None

    # Socials and Emails
    emails, socials = ([], {})
    if payload.include_contacts:
        emails, socials = extract_socials_and_emails(soup, response.text)

    # Markdown conversion
    markdown_result = None
    if payload.include_markdown:
        markdown_result = md(str(soup), heading_style="ATX", strip=['a'])
        # Clean extra blank lines
        markdown_result = re.sub(r'\n{3,}', '\n\n', markdown_result).strip()

    return ScrapeResponse(
        url=url_str,
        status_code=response.status_code,
        title=title,
        description=description,
        canonical_url=canonical_url,
        emails=emails,
        social_links=socials,
        markdown_content=markdown_result
    )
