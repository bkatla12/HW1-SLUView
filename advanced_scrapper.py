import requests
from bs4 import BeautifulSoup
import time
import json
import argparse
from urllib.parse import urljoin, urlparse, parse_qs, urlencode, urlunparse

def get_soup(url, headers):
    resp = requests.get(url, headers=headers, timeout=10)
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")

def parse_reviews_from_soup(soup):
    reviews = []
    
    review_blocks = soup.select("li div[data-review-id]")
    for div in review_blocks:
        try:
            # Reviewer name
            reviewer_elem = div.select_one("a[href*='/user_details?']")
            reviewer_name = reviewer_elem.get_text(strip=True) if reviewer_elem else None

            # Rating (Yelp uses aria-label like "5 star rating")
            rating_elem = div.select_one("div[aria-label*='star rating']")
            rating = rating_elem["aria-label"] if rating_elem else None

            # Date
            date_elem = div.select_one("span[class*='css-']")
            date_text = date_elem.get_text(strip=True) if date_elem else None
            
            text_elem = div.select_one("span[class*='raw__']")
            review_text = text_elem.get_text(" ", strip=True) if text_elem else None

            reviews.append({
                "reviewer": reviewer_name,
                "rating": rating,
                "date": date_text,
                "text": review_text
            })
        except Exception as e:
            print("Skipping review due to parse error:", e)
    return reviews

def build_offset_url(base_url, offset):
    """Yelp paginates with ?start=0, ?start=20, etc."""
    parsed = urlparse(base_url)
    qs = parse_qs(parsed.query)
    qs["start"] = [str(offset)]
    new_q = urlencode(qs, doseq=True)
    newp = parsed._replace(query=new_q)
    return urlunparse(newp)

def scrape_reviews(base_url, max_pages=3, delay=2.0):
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64)"}
    all_reviews = []
    offset = 0

    for page in range(max_pages):
        url = build_offset_url(base_url, offset)
        print(f"Scraping page {page+1}: {url}")
        try:
            soup = get_soup(url, headers)
        except Exception as e:
            print("Failed to fetch page:", e)
            break

        reviews = parse_reviews_from_soup(soup)
        if not reviews:
            print("No more reviews found. Stopping.")
            break

        all_reviews.extend(reviews)
        offset += 20
        time.sleep(delay)

    return all_reviews

def main():
    parser = argparse.ArgumentParser(description="Scrape Yelp reviews for a business")
    parser.add_argument("--pages", type=int, default=3, help="Number of pages (default 3)")
    parser.add_argument("--out", type=str, default="data.json", help="Output JSON file")
    args = parser.parse_args()

    url = "https://www.yelp.com/biz/the-bungalows-at-calistoga-calistoga/2"
    reviews = scrape_reviews(url, max_pages=args.pages)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(reviews, f, ensure_ascii=False, indent=2)

    print(f"Scraped {len(reviews)} reviews. Saved to {args.out}")

if __name__ == "__main__":
    main()
