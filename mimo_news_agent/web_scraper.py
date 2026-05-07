"""
Web Scraper Tool
Fetches and extracts readable content from web pages
"""
import re
import time
import random
from typing import Optional
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup


class WebScraper:
    """Tool for scraping web content"""

    DEFAULT_HEADERS = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }

    def __init__(self, timeout: int = 30, delay: float = 1.0, max_retries: int = 3):
        self.timeout = timeout
        self.delay = delay  # Delay between requests (for rate limiting)
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update(self.DEFAULT_HEADERS)

    def fetch(self, url: str, retry_count: int = 0) -> dict:
        """
        Fetch and extract content from a URL.

        Args:
            url: Target URL
            retry_count: Current retry attempt

        Returns:
            Dict with url, title, content, author, date, and metadata
        """
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        try:
            # Respect rate limiting
            if retry_count == 0:
                time.sleep(self.delay + random.uniform(0, 0.5))

            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()

            # Determine content type
            content_type = response.headers.get("Content-Type", "")

            # Handle different content types
            if "text/html" in content_type:
                return self._parse_html(url, response.text)
            elif "application/json" in content_type:
                return self._parse_json(url, response.text)
            else:
                return {
                    "url": url,
                    "title": "",
                    "content": response.text[:5000],
                    "author": "",
                    "date": "",
                    "source": self._extract_domain(url),
                    "success": True,
                }

        except requests.exceptions.Timeout:
            if retry_count < self.max_retries:
                return self.fetch(url, retry_count + 1)
            return {"url": url, "success": False, "error": "Request timeout"}

        except requests.exceptions.HTTPError as e:
            if retry_count < self.max_retries and e.response.status_code in (429, 500, 502, 503):
                time.sleep(2 ** retry_count)  # Exponential backoff
                return self.fetch(url, retry_count + 1)
            return {"url": url, "success": False, "error": f"HTTP {e.response.status_code}"}

        except requests.exceptions.RequestException as e:
            return {"url": url, "success": False, "error": str(e)}

    def _parse_html(self, url: str, html: str) -> dict:
        """Parse HTML content and extract article data"""
        soup = BeautifulSoup(html, "html.parser")

        # Try multiple methods to extract title
        title = self._extract_title(soup)

        # Try multiple methods to extract main content
        content = self._extract_content(soup)

        # Try to extract author
        author = self._extract_author(soup)

        # Try to extract date
        date = self._extract_date(soup)

        # Extract source/domain
        source = self._extract_domain(url)

        return {
            "url": url,
            "title": title,
            "content": content,
            "author": author,
            "date": date,
            "source": source,
            "success": True,
            "word_count": len(content) if content else 0,
        }

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract title from various meta tags and elements"""
        # og:title
        og_title = soup.find("meta", property="og:title")
        if og_title and og_title.get("content"):
            return og_title["content"].strip()

        # Twitter title
        twitter_title = soup.find("meta", attrs={"name": "twitter:title"})
        if twitter_title and twitter_title.get("content"):
            return twitter_title["content"].strip()

        # h1 in article
        h1 = soup.find("h1")
        if h1:
            return h1.get_text().strip()

        # title tag
        title_tag = soup.find("title")
        if title_tag:
            return title_tag.get_text().strip()

        return ""

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """Extract main article content"""
        # Remove unwanted elements
        for tag in soup.find_all(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # Try common article content selectors
        content_selectors = [
            # WeChat
            {"class": "rich_media_content"},
            {"id": "js_content"},
            # General article
            {"class": re.compile(r"article|content|post|entry|main", re.I)},
            {"id": re.compile(r"article|content|post|entry|main", re.I)},
            # News
            {"class": re.compile(r"news|article|story", re.I)},
            # Fallback
            {"tag": "article"},
        ]

        for selector in content_selectors:
            if "class" in selector:
                elements = soup.find_all(class_=selector.get("class"))
            elif "id" in selector:
                elements = soup.find_all(id=selector.get("id"))
            elif "tag" in selector:
                elements = soup.find_all(selector["tag"])
            else:
                continue

            for elem in elements:
                text = elem.get_text(separator="\n", strip=True)
                if len(text) > 200:  # Minimum content threshold
                    return text

        # Fallback: get all paragraph text
        paragraphs = soup.find_all("p")
        content_parts = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            if len(text) > 20:  # Filter out short/boilerplate text
                content_parts.append(text)

        return "\n\n".join(content_parts) if content_parts else ""

    def _extract_author(self, soup: BeautifulSoup) -> str:
        """Extract author information"""
        # meta author
        meta_author = soup.find("meta", attrs={"name": "author"})
        if meta_author and meta_author.get("content"):
            return meta_author["content"].strip()

        # og:article:author
        og_author = soup.find("meta", property="og:article:author")
        if og_author and og_author.get("content"):
            return og_author["content"].strip()

        # common author class/id patterns
        author_selectors = [
            {"class": re.compile(r"author|editor|byline", re.I)},
            {"id": re.compile(r"author|editor|byline", re.I)},
        ]

        for selector in author_selectors:
            elem = soup.find(class_=selector.get("class")) if "class" in selector else None
            if not elem:
                elem = soup.find(id=selector.get("id")) if "id" in selector else None
            if elem:
                text = elem.get_text(strip=True)
                if text and len(text) < 100:  # Author name shouldn't be too long
                    return text

        return ""

    def _extract_date(self, soup: BeautifulSoup) -> str:
        """Extract publication date"""
        # meta article:published_time
        time_meta = soup.find("meta", property="article:published_time")
        if time_meta and time_meta.get("content"):
            return time_meta["content"][:10]  # Return just the date part

        # time tag with datetime
        time_tag = soup.find("time")
        if time_tag and time_tag.get("datetime"):
            return time_tag["datetime"][:10]

        # meta property date
        date_meta = soup.find("meta", property="og:article:modified_time")
        if date_meta and date_meta.get("content"):
            return date_meta["content"][:10]

        return ""

    def _extract_domain(self, url: str) -> str:
        """Extract domain from URL"""
        parsed = urlparse(url)
        return parsed.netloc.replace("www.", "")

    def batch_fetch(self, urls: list[str]) -> list[dict]:
        """
        Fetch multiple URLs with rate limiting.

        Args:
            urls: List of URLs to fetch

        Returns:
            List of result dicts
        """
        results = []
        for i, url in enumerate(urls):
            print(f"[{i+1}/{len(urls)}] Fetching: {url}")
            result = self.fetch(url)
            results.append(result)
            if result.get("success"):
                print(f"  ✓ Success ({result.get('word_count', 0)} words)")
            else:
                print(f"  ✗ Failed: {result.get('error', 'Unknown error')}")
        return results


def fetch_news_article(url: str) -> dict:
    """Convenience function to fetch a single news article"""
    scraper = WebScraper()
    return scraper.fetch(url)
