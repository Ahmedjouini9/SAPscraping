import pandas as pd
import os
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..')))
import logging    
from core.data_extractor import DataExtractor


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DataE(DataExtractor):
    def __init__(self, csv_filepath):
        self.csv_filepath = csv_filepath
        self.data = []


    
def main():
    extractor = DataExtractor()
    extractor.process_urls_from_csv(r"C:\Users\ahmed\Desktop\webScraping\src\modules\logistics\mm\mm.csv")
    # Now extractor.data contains all the scraped data
    # You can save it to a file or process it further
    df = pd.DataFrame(extractor.data)
    df.to_csv('scraped_data.csv', index=False)
    dp = extractor.filter_question_owner_replies(extractor.data)
    dj = pd.DataFrame(dp)
    dj.to_csv('filtered_scraped_data.csv', index=False)
    extractor.clean_and_translate_json(extractor.data, "MM", "logistics","logistics_mm.csv")
    logging.info("Data extraction complete. Saved to scraped_data.csv")

if __name__ == "__main__":
    main()

    
