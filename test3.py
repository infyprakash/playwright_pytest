import csv
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

f = open('record.txt','w')

def scrape(url):
    data = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        url = url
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
                k = i


        for i in range(len(data_container)):
            if i==k:
                continue
            else:
                data[i]=data_container[i].inner_text().split("\n")


        all_details_btn = page.get_by_text("All details", exact=False)
        if all_details_btn.is_visible():
            all_details_btn.click()
            page.wait_for_timeout(1000)

        sections = ["Specifications","Description","Manufacturer info","Warranty","Features"]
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
                child_divs = container.locator(":scope > div > div")
                count = child_divs.count()
                
                data[section]=child_divs.nth(k).inner_text().split("\n")
    return data

def clean(data):
    data = [item for item in data if item.strip() ]
    duplicates = ["General","Specifications","Description","Manufacturer info","All details", "Features","Hot Deal",'Warranty', 'In the Box']
    data = [item for item in data if item not in duplicates]
    return data

def remove_duplicates(data):
    spec = []
    for item in data:
        if item not in spec:
            spec.append(item)
    return spec


raw_data = scrape("https://www.flipkart.com/classmate-invento-geometry-box/p/itmf45m5k57pxdqr?pid=GBXFJHJDWHTBRKQJ&lid=LSTGBXFJHJDWHTBRKQJFQZVUU&marketplace=FLIPKART&store=d69%2Fthr&srno=b_1_3&otracker=browse&fm=neo%2Fmerchandising&iid=en_njUORagjm7l0xzKcELRo-gsuJRMgFjqqeoTTuYEoG6ABp4Gt34C2Ql7u4NrtI6VDGdTAC6kfo3il4z4_lcn7c0Ksf8s6I2Oz2HOgbXTo_9U%3D&ppt=clp&ppn=toys-baby-2025-new-at-store&ssid=8ut212xwbk0000001775466138147&ov_redirect=true&ov_redirect=true")
cleaned_data = {}
for key,value in list(raw_data.items()):
    if 'AD' in raw_data[key]:
        raw_data.pop(key)
        continue
    cleaned_data[key] = clean(value)
    if key=='Specifications':
        cleaned_data[key] = remove_duplicates(cleaned_data[key])
print(cleaned_data)


