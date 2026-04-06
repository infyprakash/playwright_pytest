from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time 

def robust_scroll(page):
    # 1. Ensure the page has focus
    page.click("body")
    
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

# def robust_scroll(page):
#     page.click("body")
    
#     last_height = page.evaluate("document.body.scrollHeight")
    
#     while True:
#         for _ in range(20):
#             page.mouse.wheel(0, 1000)  
#             page.wait_for_timeout(100) 
        
#         # 3. Give the network time to catch up
#         page.wait_for_load_state("networkidle")
#         page.wait_for_timeout(2000) 
        
#         page.keyboard.press("End")
#         # time.sleep(2)
#         page.keyboard.press("End")
#         # page.wait_for_timeout(2000)
#         # time.sleep(2)
        
#         page.wait_for_load_state("networkidle")
#         page.wait_for_timeout(2000)

#         new_height = page.evaluate("document.body.scrollHeight")

#         # 4. Check if height increased
#         if new_height == last_height:

#             page.keyboard.press("End")
#             page.wait_for_timeout(2000)
#             time.sleep(1)
#             page.keyboard.press("End")
            
            
#             if new_height == last_height:
#                 print("Reached the end of the page.")
#                 break
                
#         last_height = new_height
#         print(f"Scrolled to new height: {last_height}")


with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    url = "https://www.flipkart.com/skoll-women-heels/product-reviews/itmf3wy6fbqybaad?pid=SNDFFMGTUTZH3SFY&lid=LSTSNDFFMGTUTZH3SFYHSQJNM&marketplace=FLIPKART"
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
    # for i in range(count):
    #     div = children_div.nth(i)
    #     print(div.inner_text().split("\n"))
    #     print("-" * 100)




    # child1_div_raw = child1_div.evaluate("elements => elements.outerHTML")
    # bsobj = BeautifulSoup(child1_div_raw,'html.parser')
    # parent = bsobj.find("div")
    # children_div = parent.find_all(recursive=False)
    # for div in children_div:
    #     print(div.text)
    #     print("-"*150)

