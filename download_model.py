import os
import socket

# ზრდის კავშირის მოცდის დროს (Timeout) 100 წამამდე
socket.setdefaulttimeout(100)

print("⏳ იწყება მოდელის (all-MiniLM-L6-v2) ჩამოტვირთვა...")
print("გთხოვთ დაელოდოთ და არ გათიშოთ, ინტერნეტის სიჩქარის მიხედვით შეიძლება დაგვიანდეს...")

try:
    from langchain_huggingface import HuggingFaceEmbeddings
    
    # ეს ბრძანება იძულებით ჩამოტვირთავს მოდელს და შეინახავს ქეშში
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # სატესტო გაშვება, რომ დავრწმუნდეთ მუშაობს
    test = embeddings.embed_query("test")
    
    print("\n✅ მოდელი წარმატებით ჩამოიტვირთა და შენახულია!")
    print("ახლა შეგიძლიათ გაუშვათ 'streamlit run main.py'")
    
except Exception as e:
    print(f"\n❌ შეცდომა: {e}")
    print("სცადეთ თავიდან გაუშვათ ეს სკრიპტი.")