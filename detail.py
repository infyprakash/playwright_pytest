import csv
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

f = open('record.txt','w')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    url = "https://www.flipkart.com/skoll-women-heels/p/itmf3wy6fbqybaad?pid=SNDFFMGTUTZH3SFY&lid=LSTSNDFFMGTUTZH3SFYHSQJNM&marketplace=FLIPKART&store=osp%2Fiko%2F6q1&srno=b_1_1&otracker=nmenu_sub_Women_0_Heels&fm=neo%2Fmerchandising&iid=en_6Nr_I2XIXEBjurXTeP0mKSP4_wMz3YA3puF1U9u3S3L9RHPrZklzi0O8O0Q34rJ9nkWMWMwksHgDV3meyi5CDA%3D%3D&ppt=browse&ppn=browse&ssid=91ehaput1s0000001775402475279&ov_redirect=true"
    page = browser.new_page()
    page.goto(url=url)

    # initial load 

    container = page.locator('xpath=//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]')
    attributes = container.evaluate(
        """(element) => {
        const attrs = {};
        for (const attr of element.attributes) {
        attrs[attr.name] = attr.value;
        }
        return attrs;
        }""")
    data_container = container.locator(f'.{attributes["class"]}').all()
    
    k = 0
    for i in range(len(data_container)):
        if data_container[i].get_by_text("Specifications",exact=True).first.is_visible():
            k=i+1
    print(k)
    #initial load ends


    all_details_btn = page.get_by_text("All details", exact=False)
    if all_details_btn.is_visible():
        all_details_btn.click()
        page.wait_for_timeout(1000)

    sections = ["Specifications","Description","Manufacturer info"]
    for section in sections:
        x = page.get_by_text(section,exact=True).first
        if x.is_visible():
            x.click()
            page.wait_for_timeout(600)
            y = page.get_by_text("See more", exact=True).first
            if y.is_visible():
                y.click()
                page.wait_for_timeout(600)



            page.wait_for_timeout(600)
            container = page.locator('xpath=//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]')
            attributes = container.evaluate(
                """(element) => {
                const attrs = {};
                for (const attr of element.attributes) {
                attrs[attr.name] = attr.value;
                }
                return attrs;
                }""")
            data_container = container.locator(f'.{attributes["class"]}').all()
            print(data_container[k-1].inner_text().split("\n"))


    