import csv
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

f = open('record.txt','w')

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    url = "https://www.flipkart.com/oyo-baby-cotton-bed-protecting-mat/p/itm2e2beef83b14f?pid=MATHEGVGYHNCN8FZ&lid=LSTMATHEGVGYHNCN8FZXYTN9Q&marketplace=FLIPKART&store=kyh%2F7j3&srno=b_1_8&otracker=browse&fm=organic&iid=en_9dLhA-SVdQEdioXx8QCHQpgSQOJbnSnnvZ5LZfr2fCEjJ7DbYaB0ksx8CmYnK3pVMleNR3MppacnVgdylyTC7vUFjCTyOHoHZs-Z5_PS_w0%3D&ppt=browse&ppn=browse&ssid=34l0vvbf280000001775282821152&ov_redirect=true&ov_redirect=true"
    page = browser.new_page()
    page.goto(url=url)
    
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
    data = {}
    for i in range(len(data_container)):
        if i==2:
            more_button = data_container[i].get_by_text("more", exact=False)
            if more_button.is_visible():
                more_button.click()
                page.wait_for_timeout(500) 
            expanded_text = data_container[i].inner_text()
            data['title'] = expanded_text
        if i==3:
            data['rating'] = data_container[i].inner_text()
        if i==4:
            data['price'] = data_container[i].inner_text()
        if i==7:
            data['partner'] = data_container[i].inner_text()
            # print(data_container[i].inner_text().split("\n"))
        if i==11:
            highlights = data_container[i].get_by_text("Product highlights", exact=False)
            if highlights.is_visible():
                page.wait_for_timeout(500)
            # print(data_container[i].inner_text().split("\n"))
            data['product_highlights'] = data_container[i].inner_text()
        
        if i == 12:
            all_details_btn = data_container[i].get_by_text("All details", exact=False)
            if all_details_btn.is_visible():
                all_details_btn.click()
                page.wait_for_timeout(1000)
        
            sections = {
                "Specifications": 'xpath=//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]/div/div[13]/div/div/div/div/div/div/div[1]/div/div/div[2]/div/div/div[2]/div', 
                "Description": 'xpath=//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]/div/div[13]/div/div/div/div/div/div/div[1]/div/div/div[2]/div/div/div[2]/div', 
                "Manufacturer info": 'xpath=//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]/div/div[13]/div/div/div/div/div/div/div[1]/div/div/div[2]/div/div/div[2]/div'
            }
            details_output = {}
            for name, selector in sections.items():
                tab_trigger = page.get_by_text(name, exact=True).first
                if tab_trigger.is_visible():
                    tab_trigger.click()
                    page.wait_for_timeout(500)
            
                if name=='Specifications':
                    page.wait_for_timeout(600)
                    see_more = page.locator(selector).get_by_text("See more", exact=True)
                    # see_more = page.locator('//*[@id="slot-list-container"]/div/div[2]/div/div/div/div[1]/div/div[2]/div/div[13]/div/div/div/div/div/div/div[1]/div/div/div[2]/div/div/div[2]/div/div/div/div/div/div[2]/div/div').get_by_text("See more", exact=True)
                    if see_more.is_visible():
                        see_more.click()
                        page.wait_for_timeout(600)

                
                content = page.locator(selector).first.inner_text()
                # print(content.split("\n"))
                details_output[name] = content
            data['full_details'] = details_output
                
    print(data)

        # div_html = item.evaluate_all("elements => elements.map(el => el.outerHTML)")
        # bsobj = BeautifulSoup(div_html[0],'html.parser')
        # all_divs = bsobj.find_all("div")
        # print([div.text for div in all_divs])
        # print("\n\n")