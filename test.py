import csv
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()
    
    page.goto("https://www.flipkart.com/beauty-and-grooming/bath-shower/bath-essentials/body-wash/pr?sid=g9b,5nz,b1b,bwa&p[]=facets.fulfilled_by%255B%255D%3DF-Assured&otracker=categorytree")
    divs = page.locator('div[data-id]').all()
    try:
        data = []
        for div in divs:
            
            # inner_as =  div.locator('a').all()
            htmls = div.locator('a').evaluate_all('elements => elements.map(el => el.outerHTML)')
            d = {}
            for i in range(len(htmls)):
                bsobj = BeautifulSoup(htmls[i],'html.parser')
                if i==0:
                    d['href'] = bsobj.find('a')['href']
                    # d['src'] = bsobj.find('img')['src']
                # if i==1:
                #     d['description'] = bsobj.find('a').text
                # if i==2:
                #     prices_raw = bsobj.find_all('div')
                #     prices = ".".join([raw.text for raw in prices_raw])
                #     d['prices'] = prices
                data.append(d)
        
        fieldnames = sorted(set().union(*(d.keys() for d in data)))
        with open('products.csv', 'w', newline='', encoding='utf-8') as output_file:
            dict_writer = csv.DictWriter(output_file, fieldnames=fieldnames)
            dict_writer.writeheader()
            dict_writer.writerows(data)
    except Exception as e:
        print(e)

    browser.close()