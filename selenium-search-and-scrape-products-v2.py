import csv
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException

# Function to scrape data from a page
def scrape_data(driver):
    data = {}
    
    def scrape_element(css_selector, multiple=False):
        try:
            if multiple:
                elements = driver.find_elements(By.CSS_SELECTOR, css_selector)
                return [element.get_attribute('innerHTML').strip() for element in elements]
            else:
                return driver.find_element(By.CSS_SELECTOR, css_selector).get_attribute('innerHTML').strip()
        except NoSuchElementException:
            return "not found"

    def scrape_image_links(css_selector):
        try:
            images = driver.find_elements(By.CSS_SELECTOR, css_selector)
            links = [image.get_attribute('src').split('?')[0] for image in images if image.get_attribute('src').startswith("https://shop.parkhillcollection.com/assets/images/items/")]
            return ','.join(links)
        except NoSuchElementException:
            return "not found"

    def scrape_bx_pager_inner_html(css_selector):
        try:
            # Find all elements matching the selector
            elements = driver.find_elements(By.CSS_SELECTOR, css_selector)
            # Extract and concatenate the inner HTML of all matched elements
            inner_html = ','.join([element.get_attribute('innerHTML').strip() for element in elements])
            return inner_html
        except NoSuchElementException:
            return "not found"


    data['breadcrumb'] = scrape_element('.global-views-breadcrumb')
    data['title'] = scrape_element('.product-details-full-content-header-title')
    data['sku'] = scrape_element('.product-line-sku-value')
    data['main_image'] = scrape_image_links('.product-details-image-gallery-container:nth-child(2) > img')
    data['additional_images'] = scrape_bx_pager_inner_html('.bx-pager')
    data['details'] = scrape_element('#product-details-information-tab-content-container-0')
    data['additional_info'] = scrape_element('.product-details-information-tab-content', multiple=True)
    print(data)  # Debug: Print scraped data to see if it's being collected

    return data

# Read product URLs from CSV
with open('input.csv', newline='', encoding='utf-8') as file:
    reader = csv.reader(file)
    product_urls = [row[0] for row in reader]

# Set up the Selenium WebDriver
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
driver = webdriver.Chrome(options=chrome_options)
driver.implicitly_wait(10)

output_data = []

# Loop through URLs
for url in product_urls:
    driver.get(url)
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, '.product-details-full-content-header-title')))
    
    scraped_data = scrape_data(driver)
    scraped_data['product_url'] = url
    output_data.append(scraped_data)

driver.quit()

# Write output to CSV
df = pd.DataFrame(output_data)
df.to_csv('output.csv', index=False, encoding='utf-8')
