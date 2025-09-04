from abc import ABC
import os
import re
import sys
import json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
import logging
import google.generativeai as genai
from deep_translator import GoogleTranslator
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from src.core.web_scraper import WebScraper
import pandas as pd
from selenium.webdriver.common.by import By



class DataExtractor(ABC):

    def __init__(self):
        self.data = []

    def process_urls_from_csv(self, csv_filepath):
        """Reads URLs from a CSV and processes each one. This is your 'go through every URL' method."""
        try:
            df = pd.read_csv(csv_filepath)
            urls = df['URL'].tolist()
            logging.info(f"Found {len(urls)} URLs to process.")

            for url in urls:
                self.process_single_page(url) # Core method for each page
                logging.info(f"Processed URL: {url}")

        except FileNotFoundError:
            logging.error(f"CSV file not found: {csv_filepath}")

    def process_single_page(self, url):
        """Scrapes all posts from a page. For each post, extracts username and content."""
        scraper = WebScraper(url)
        scraper.open_website()
        wait = WebDriverWait(scraper.driver, 10)

        page_data = {"url": url, "question":{} , "replies": []}
        

        try:
            # 1. Find ALL post containers on the page
            posts = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".collapse.show")))
            logging.info(f"Found {len(posts)} posts to scrape.")

            # 2. Loop through each post
            for index, post in enumerate(posts):
                try:
                    # 3. Find username INSIDE this post
                    username_element = post.find_element(By.CSS_SELECTOR, "a.btn-sm")
                    username = username_element.text

                    # 4. Find content INSIDE this post  
                    content_element = post.find_element(By.CSS_SELECTOR, ".message")
                    raw_content = content_element.text
                    content = self.clean_scraped_text(raw_content)

                    post_data = {"username": username, "content": content}

                    if index == 0:
                        page_data["question"] = post_data
                    else:
                        page_data["replies"].append(post_data)
                    
                    logging.info(f"Scraped post by: {username}")

                except Exception as e:
                    logging.error(f"Failed to scrape a post: {str(e)}")
                    continue

            self.data.append(page_data)
        except Exception as e:
                    logging.error(f"Failed to find posts on page: {str(e)}")
        finally:
                    scraper.close_website()

                # 6. Return all scraped data
        

    def gemini_translate(text, target_lang="English"):
        if not text.strip():
            return ""

        model = genai.GenerativeModel("gemini-pro")
        prompt = f"Translate the following text to {target_lang}:\n\n{text}"
        
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"[WARN] Gemini translation failed: {e}")
            return ""


    def clean_scraped_text(self, text: str) -> str:
        if not text:
            return ""
        text = re.sub(r"Bearbeitet vom Benutzer.*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"www\..*\.de", "", text, flags=re.IGNORECASE)
        text = re.sub(r"_+", "", text)
        text = re.sub(r"edited by the user.*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"Reason:.*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def clean_and_translate_json(self, data, module, sap_module, output_file, target_lang="English"):
        genai.configure(api_key="")  # Replace with your actual Gemini key
        model = genai.GenerativeModel("gemini-pro")

        def gemini_translate(text):
            cleaned = self.clean_scraped_text(text)
            if not cleaned:
                return ""
            prompt = f"Translate the following text to {target_lang}:\n\n{cleaned}"
            try:
                response = model.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                print(f"[WARN] Gemini translation failed: {e}")
                return ""

        cleaned_data = []
        for page in data:
            # Clean and translate question
            question_raw = page["question"].get("content", "")
            translated_question = gemini_translate(question_raw)

            # Clean and translate replies
            translated_replies = []
            for r in page["replies"]:
                reply_raw = r.get("content", "")
                translated_reply = gemini_translate(reply_raw)
                translated_replies.append({"content": translated_reply})

            cleaned_page = {
                "SAP": sap_module,
                "Module": module,
                "question": {"content": translated_question},
                "replies": translated_replies
            }
            cleaned_data.append(cleaned_page)

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(cleaned_data, f, ensure_ascii=False, indent=4)

        print(f"✅ Cleaned and translated data saved to {output_file}")
        return cleaned_data


    def filter_question_owner_replies(self, information):
        """
        Filters out replies that were written by the same user as the question.
        Updates self.data in place.
        """
        for page in information:
            question_user = page["question"]["username"]
            filtered_replies = [
                reply for reply in page["replies"] if reply["username"] != question_user
            ]
            page["replies"] = filtered_replies
            logging.info(
                f"Page {page['url']} cleaned: kept {len(filtered_replies)} replies out of {len(page['replies'])}"
            )
        return information


 

