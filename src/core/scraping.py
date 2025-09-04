import pandas as pd
import ast
import json
import re
import google.generativeai as genai

def clean_scraped_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"Bearbeitet vom Benutzer.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"www\..*\.de", "", text, flags=re.IGNORECASE)
    text = re.sub(r"_+", "", text)
    text = re.sub(r"edited by the user.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"Reason:.*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def clean_and_translate_from_csv(csv_file, module, sap_module, output_file, target_lang="English"):
    genai.configure(api_key="")  # Replace with your actual Gemini key
    model = genai.GenerativeModel("models/gemini-2.5-pro")

    def parse_if_str(obj):
        if isinstance(obj, str):
            try:
                return ast.literal_eval(obj)
            except:
                return obj
        return obj

    def gemini_translate(text):
        cleaned = clean_scraped_text(text)
        if not cleaned:
            return ""
        prompt = f"Translate the following text to {target_lang}:\n\n{cleaned}"
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"[WARN] Gemini translation failed: {e}")
            return ""

    df = pd.read_csv(csv_file)
    cleaned_data = []

    for _, row in df.iterrows():
        question_dict = parse_if_str(row.get("question"))
        replies_list = parse_if_str(row.get("replies"))

        question_content = ""
        if isinstance(question_dict, dict):
            question_content = question_dict.get("content", "").replace("\n", " ").strip()
        translated_question = gemini_translate(question_content)

        translated_replies = []
        if isinstance(replies_list, list):
            for r in replies_list:
                if isinstance(r, dict):
                    reply_content = r.get("content", "").replace("\n", " ").strip()
                    translated_reply = gemini_translate(reply_content)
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
