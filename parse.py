from bs4 import BeautifulSoup
import json
import csv

# Load HTML
with open("listing_ua.html", encoding="utf-8") as f:
    soup = BeautifulSoup(f, "html.parser")

# Extract business info
business_name = soup.select_one("h1.y-css-olzveb").get_text(strip=True)
rating = soup.select_one("div[aria-label*='star rating']")["aria-label"]
address = soup.select_one("p.y-css-p0gpmm").get_text(strip=True)
category = "Motels and Inns"
review_count_tag = soup.find("span", string=lambda t: "review" in t.lower() if t else False)
review_count = review_count_tag.get_text(strip=True) if review_count_tag else "N/A"

# Extract reviews
reviews = []
review_blocks = soup.select(".y-css-4cg16w")[:5]

for rb in review_blocks:
    reviewer = rb.select_one(".y-css-r9l08y")
    reviewer_name = reviewer.get_text(strip=True) if reviewer else "Unknown"

    star_tag = rb.select_one("div[aria-label*='star rating']")
    stars = star_tag["aria-label"] if star_tag else "N/A"

    date_tag = rb.select_one(".y-css-ih6eve")
    date = date_tag.get_text(strip=True) if date_tag else "Unknown"

    text_tag = rb.find("p")
    text = text_tag.get_text(" ", strip=True) if text_tag else ""

    reviews.append({
        "business_name": business_name,
        "category": category,
        "city": "Calistoga, CA",
        "overall_rating": rating,
        "review_count": review_count,
        "reviewer": reviewer_name,
        "stars": stars,
        "date": date,
        "review_text": text
    })

# Save to JSON
with open("parsed.json", "w", encoding="utf-8") as jf:
    json.dump(reviews, jf, indent=2, ensure_ascii=False)
