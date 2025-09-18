import os
import json
import pytesseract
from PIL import Image
import pdf2image
import re

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

folder_path = "AncientEgyptBooks"
output_file = "knowledge.json"
data = []

def clean_text(text):
    text = os.linesep.join([s for s in text.splitlines() if s])
    text = re.sub(r'[^\u0600-\u06FF\s\d.,;?!-]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_text_from_image(image):
    return pytesseract.image_to_string(image, lang='ara')

def chunk_text(text, chunk_size=500):
    words = text.split()
    for i in range(0, len(words), chunk_size):
        yield " ".join(words[i:i + chunk_size])

for filename in os.listdir(folder_path):
    if filename.endswith(".pdf"):
        file_path = os.path.join(folder_path, filename)
        print(f"بنقرأ: {filename} باستخدام OCR")
        try:
            pages = pdf2image.convert_from_path(file_path, poppler_path=r'C:\Users\motherboard\OneDrive\Desktop\poppler-25.07.0\Library\bin')
            full_text = ""
            for page_image in pages:
                full_text += extract_text_from_image(page_image) + "\n"

            cleaned_full_text = clean_text(full_text)
            
            for chunk in chunk_text(cleaned_full_text, chunk_size=500):
                if len(chunk.split()) > 10: 
                    data.append({
                        "source": filename,
                        "content": chunk
                    })
        except Exception as e:
            print(f" خطأ أثناء معالجة ملف {filename}: {e}")

with open(output_file, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f" النصوص كلها اتحفظت في {output_file}")