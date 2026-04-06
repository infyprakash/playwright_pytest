from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time 

def robust_scroll(page):
    # 1. Ensure the page has focus
    # page.click("body")
    page.mouse.click(10, 10)
    
    last_height = page.evaluate("document.body.scrollHeight")
    
    while True:
        # 2. Use the Mouse Wheel to simulate physical scrolling
        # This triggers 'scroll' events that scrollTo(0, height) sometimes misses
        for _ in range(10):
            page.mouse.wheel(0, 800)  # Scroll down 800 pixels at a time
            page.wait_for_timeout(100) # Small pause for smoothness
            
        # 3. Give the network time to catch up
        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000) 
        
        new_height = page.evaluate("document.body.scrollHeight")
        
        # 4. Check if height increased
        if new_height == last_height:
            # Final attempt: Press 'End' to be sure
            page.keyboard.press("End")
            page.wait_for_timeout(2000)
            new_height = page.evaluate("document.body.scrollHeight")
            
            if new_height == last_height:
                print("Reached the end of the page.")
                break
                
        last_height = new_height
        print(f"Scrolled to new height: {last_height}")


data = []
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    url = "https://www.flipkart.com/classmate-invento-geometry-box/product-reviews/itmf45m5k57pxdqr?pid=GBXFJHJDWHTBRKQJ&lid=LSTGBXFJHJDWHTBRKQJFQZVUU&marketplace=FLIPKART"
    page = browser.new_page()
    page.goto(url=url)
    
    while page.get_by_text('hang on, loading content').is_visible():
        robust_scroll(page=page)
        page.wait_for_load_state("networkidle")

    parent_div = page.locator("div#slot-list-container")
    children = parent_div.locator(":scope > div")
    first_child = parent_div.locator(":scope > div").first
    children_div = first_child.locator(":scope > div")
    count = children_div.count()
    print(count)
    for i in range(count):
        div = children_div.nth(i)
        data.append(div.inner_text().split("\n"))
        # print("-" * 100)



import pandas as pd
import re

reviews_raw = data

def clean_review(review):
    cleaned = {}

    # 1. Rating
    cleaned['rating'] = float(review[0]) if review[0].replace('.', '', 1).isdigit() else None

    # Remove bullet if exists
    review = [x for x in review if x != '•']

    # 2. Extract date
    date = None
    for item in review:
        if '·' in item:
            date = item.replace('·', '').strip()
    cleaned['review_date'] = date

    # 3. Verified Purchase
    cleaned['is_verified'] = any('Verified' in x for x in review)

    # 4. Helpful votes
    helpful_votes = 0
    for i, val in enumerate(review):
        if val == 'Helpful':
            if i + 1 < len(review) and review[i+1].isdigit():
                helpful_votes = int(review[i+1])
    cleaned['helpful_votes'] = helpful_votes

    # 5. Extract reviewer name (heuristic: comes before location)
    reviewer = None
    location = None

    for i in range(len(review)):
        if review[i].startswith(','):
            location = review[i].replace(',', '').strip()
            reviewer = review[i-1]
            break

    cleaned['reviewer_name'] = reviewer
    cleaned['location'] = location

    # 6. Extract title
    cleaned['title'] = review[1] if len(review) > 1 else None

    # 7. Extract review text
    # Everything between title and reviewer
    text_parts = []
    for item in review[2:]:
        if item == reviewer:
            break
        if item not in ['Helpful', 'Verified Purchase'] and '·' not in item:
            text_parts.append(item)

    cleaned['review_text'] = " ".join(text_parts).strip()

    return cleaned


# Apply cleaning
cleaned_reviews = [clean_review(r) for r in reviews_raw]

# Convert to DataFrame
df = pd.DataFrame(cleaned_reviews)

# Save CSV
df.to_csv("flipkart_reviews_cleaned.csv", index=False)

print("Reviews CSV created successfully!")

