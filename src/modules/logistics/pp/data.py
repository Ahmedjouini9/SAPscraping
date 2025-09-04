import pandas as pd
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
import logging    
from core.data_extractor import DataExtractor
from core.scraping import clean_text


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DataE(DataExtractor):
    def __init__(self, csv_filepath):
        self.csv_filepath = csv_filepath
        self.data = []


    
def main():
    extractor = DataExtractor()
    extractor.clean_and_translate_json("", "PP" ,"logistics", "logistics_pp.json")
    logging.info("Data extraction complete. Saved to scraped_data.csv")

if __name__ == "__main__":
    main()

    
