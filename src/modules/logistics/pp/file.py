import pandas as pd
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
import logging    
from core.data_extractor import DataExtractor
from core.scraping import clean_and_translate_from_csv

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DataE(DataExtractor):
    def __init__(self, csv_filepath):
        self.csv_filepath = csv_filepath
        self.data = []


    
def main():
    clean_and_translate_from_csv("scraped_data.csv", "PP" ,"logistics", "logistics_pp.json")
    logging.info("Data extraction complete. Saved to scraped_data.csv")

if __name__ == "__main__":
    main()

    
