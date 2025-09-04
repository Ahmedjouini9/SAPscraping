from abc import ABC, abstractmethod
from time import sleep
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
)

class FetchUrls(ABC):
    def __init__(self):
        self.urls = []

    @abstractmethod
    def fetch_urls(self):
        raise NotImplementedError(
            "Subclasses must implement the fetch_urls method"
            )
    
    @abstractmethod
    def parse_to_excel(self, data_list):
        raise NotImplementedError(
            "Subclasses must implement the parse_to_excel"
            )
    
    
    def set_size_50(self, scraper, wait):
        try:
            select_container = wait.until(EC.element_to_be_clickable((By.XPATH, '//*[@id="select2-forum_ctl03_PageSize-container"]')))
            scraper.driver.execute_script("arguments[0].scrollIntoView(true);", select_container)
            select_container.click()
            option = wait.until(EC.element_to_be_clickable((By.XPATH, '//span[@class="select2-results"]//li[contains(text(), "50")]')))
            option.click()
            sleep(5)
            logging.info("Set page size to 50")
        except TimeoutException:
            logging.warning("No rows found on current page")
        