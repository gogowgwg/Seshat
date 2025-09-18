import json
from sentence_transformers import SentenceTransformer, util
import torch
import re


print("جار تحميل نموذج البحث الدلالي...")
model = SentenceTransformer("intfloat/multilingual-e5-small")
print(" تم تحميل النموذج بنجاح!")


greetings = {
    "أهلاً بك يا صديقي! كيف يمكنني مساعدتك اليوم؟": [
        "أهلاً", "سلام", "ازيك", "كيف حالك", "مرحبا", "هاي", "hello", "hi", "how are you"
    ],
    "أنا سيشات (Seshat)، مساعد آلي متخصص في تاريخ مصر القديمة. أنا أبحث في نصوص وكتب تاريخية لأجيب على أسئلتك.": [
        "من أنت", "أنت مين", "مين انت", "عرف نفسك", "مين اسمك", "من انت؟", "انت ايه", "انت مين؟"
    ]
}


greeting_texts = [text for key, texts in greetings.items() for text in texts]
greeting_answers = [key for key, texts in greetings.items() for text in texts]
greeting_embeddings = model.encode(greeting_texts, convert_to_tensor=True)


def clean_text(text):
    cleaned_text = re.sub(r'[^a-zA-Z\u0600-\u06FF\s\d.,;?!-]', '', text)
    return cleaned_text


try:
    with open("knowledge.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    
    texts = [clean_text(item["content"]) for item in data]
    text_embeddings = model.encode(texts, convert_to_tensor=True)
except FileNotFoundError:
    print(" خطأ: ملف knowledge.json غير موجود. يرجى تشغيل extract_books.py أولاً.")
    text_embeddings = torch.tensor([])
    texts = []

def get_answer(question):
    try:
        
        question_embedding = model.encode(question, convert_to_tensor=True)
        
        greeting_scores = util.cos_sim(question_embedding, greeting_embeddings)[0]
        max_greeting_score = greeting_scores.max().item()
        
        if text_embeddings.numel() == 0 or not texts:
            return "حصل خطأ، قاعدة البيانات فارغة. يرجى التأكد من تشغيل extract_books.py أولاً."
            
        text_scores = util.cos_sim(question_embedding, text_embeddings)[0]
        max_text_score = text_scores.max().item()

        
        if max_greeting_score > 0.6 and max_greeting_score > max_text_score:
            best_match_index = greeting_scores.argmax().item()
            return greeting_answers[best_match_index]

        
        best_match_index = torch.argmax(text_scores).item()
        
        relevant_context = data[best_match_index]["content"]
        
        if max_text_score < 0.2:  
            return "آسف، لا أجد إجابة لهذا السؤال في الكتب المتوفرة."
            
        return relevant_context
        
    except Exception as e:
        print(f"حدث خطأ أثناء البحث عن إجابة: {e}")
        return "حصل خطأ، حاول تاني."