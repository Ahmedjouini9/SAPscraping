import pandas as pd
from time import sleep
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
import logging
from core.fetch_urls import FetchUrls
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from core.web_scraper import WebScraper  # Assuming this is your custom class

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class FetchUrlsData(FetchUrls):
    def __init__(self, url):
        self.url = url
        self.information = []
            

    def fetch_urls(self):
        scraper = WebScraper(self.url)
        scraper.open_website()
        wait = WebDriverWait(scraper.driver, 10)

        try:
            while True:
                # Click initial element
                element = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="forum_ctl03_ctl01"]')))
                scraper.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                sleep(0.5)
                element.click()
                self.set_size_50(scraper, wait)
                try:
                    urls = wait.until(EC.presence_of_all_elements_located((By.XPATH, '//*[@id="forum"]/div/div[3]/div/div/div[2]/div')))
                    logging.info(f"Found {len(urls)} rows on current page")
                except TimeoutException:
                    logging.warning("No rows found on current page")
                    break

                # Scrape URLs
                for url in urls:
                    try:
                        link_element = url.find_element(By.XPATH, './/div//h5//a[2]')
                        href = link_element.get_attribute("href")
                        if href and href not in self.information:
                            self.information.append(href)
                            logging.info(f"Scraped URL: {href}")
                    except (NoSuchElementException, StaleElementReferenceException) as e:
                        logging.error(f"Error scraping URL from row: {str(e)}")
                        continue

                # Next page
                try:
                    next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'a[data-bs-original-title="Nächste Seite"]')))
                    scraper.driver.execute_script("arguments[0].scrollIntoView(true);", next_button)
                    sleep(0.5)
                    scraper.driver.execute_script("arguments[0].click();", next_button)
                    logging.info("Navigated to next page")
                    sleep(2)
                except TimeoutException:
                    logging.info("No more pages to scrape")
                    break

            logging.info(f"Total scraped URLs: {len(self.information)}")

        except Exception as e:
            logging.error(f"Error during URL fetching: {str(e)}")
        finally:
            scraper.close_website()

    def parse_to_excel(self, data_list):
        df = pd.DataFrame(data_list, columns=["URL"])
        df.to_csv("pm.csv", index=False)
        logging.info("URLs saved to pm.csv")

def main():
    url = "https://www.dv-treff-community.de/sap-forum/Logistik---PM-und-seine-Submodule--SM-9"
    data = FetchUrlsData(url)
    data.fetch_urls()
    data.parse_to_excel(data.information)

if __name__ == "__main__":
    main()
