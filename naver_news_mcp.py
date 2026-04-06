# naver-news-mcp.py
from typing import Any, List, Tuple
import sys
import csv
import os
import re
import time
import requests

from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP


SECTION_URLS = {
    "정치": "https://news.naver.com/section/100",
    "경제": "https://news.naver.com/section/101",
    "사회": "https://news.naver.com/section/102",
    "생활/문화": "https://news.naver.com/section/103",
    "세계": "https://news.naver.com/section/104",
    "IT/과학": "https://news.naver.com/section/105"
}

DEFAULT_SECTION_URL = "https://news.naver.com/section/105"  # IT/과학
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "ko-KR,ko;q=0.9",
}


def clean_text(s: str) -> str:
    """줄바꿈/연속 공백 제거."""
    s = re.sub(r"\s+", " ", s or "").strip()
    return s

def get_soup(url: str, timeout: int = 10) -> BeautifulSoup | None:
    try:
        res = requests.get(url, headers=HEADERS, timeout=timeout)
        res.raise_for_status()
        return BeautifulSoup(res.text, "html.parser")
    except Exception as e:
        print(f"[ERROR] GET {url} failed: {e}", file=sys.stderr)
        return None


def fetch_news_texts(url: str) -> list[str]:
    """
    섹션 첫 페이지에서 기사 제목 텍스트를 수집합니다.
    (네이버 섹션 페이지의 a.sa_text 선택자를 사용 – 스크린샷과 동일)
    """
    soup = get_soup(url)
    if not soup:
        return []

    # 섹션 페이지의 제목 링크는 보통 .sa_text 에 들어있습니다.
    titles = [clean_text(tag.get_text(strip=True)) for tag in soup.select(".sa_text")]
    print(f"[DEBUG] 추출된 텍스트 개수: {len(titles)}", file=sys.stderr)
    return [t for t in titles if t]

def fetch_news_with_links(url: str) -> list[Tuple[str, str]]:
    """
    제목과 링크를 함께 가져옵니다.
    """
    soup = get_soup(url)
    if not soup:
        return []

    items: list[Tuple[str, str]] = []
    for a in soup.select("a.sa_text"):
        title = clean_text(a.get_text(strip=True))
        href = a.get("href") or ""
        if title and href:
            # 절대경로 보정(대부분 절대 URL이지만 혹시 몰라서)
            if href.startswith("/"):
                href = f"https://news.naver.com{href}"
            items.append((title, href))
    print(f"[DEBUG] 추출된 (제목,링크) 개수: {len(items)}", file=sys.stderr)
    return items

def fetch_all_sections(max_count: int = 10) -> dict[str, list[str]]:
    all_news: dict[str, list[str]] = {}
    for section_name, url in SECTION_URLS.items():
        titles = fetch_news_texts(url)
        all_news[section_name] = titles[:max_count]
    return all_news



mcp = FastMCP("naver_news")

@mcp.tool()
async def fetch_news_all_sections(max_count: int = 10) -> str:
    all_news = fetch_all_sections(max_count)
    if not any(all_news.values()):
        return "⚠️ 뉴스 텍스트를 찾지 못했습니다."
    
    result = []
    for section, titles in all_news.items():
        result.append(f"== {section} ==")
        result.extend(titles)
        result.append("")
    return "\n".join(result)

###############################################################################
# CLI로도 사용 가능
###############################################################################

def main_cli():
    import argparse
    p = argparse.ArgumentParser(description="Naver 뉴스 크롤러 (모든 섹션)")
    p.add_argument("--mode", choices=["print", "csv", "wc"], default="print",
                   help="print: 제목 출력, csv: CSV 저장, wc: 워드클라우드")
    p.add_argument("--url", default=DEFAULT_SECTION_URL,
                   help="대상 섹션 URL (기본: IT/과학 105)")
    p.add_argument("--out", default="naver_it_news.csv", help="CSV/PNG 출력 파일명")
    p.add_argument("--max", type=int, default=100, help="최대 개수")
    args = p.parse_args()

    if args.mode == "print":
        all_news = fetch_all_sections(args.max)
        for section, titles in all_news.items():
            print(f"== {section} ==")
            for t in titles:
                print(t)
            print()
            
if __name__ == "__main__":
    mcp.run()