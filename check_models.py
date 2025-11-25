import google.generativeai as genai
import os
from dotenv import load_dotenv

# გარემოს ცვლადების ჩატვირთვა .env ფაილიდან
load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("❌ API Key ვერ მოიძებნა .env ფაილში.")
    # თუ გინდათ ხელით შეიყვანოთ, მოხსენით კომენტარი ქვედა ხაზს:
    # api_key = input("გთხოვთ შეიყვანოთ თქვენი Google API Key: ")
else:
    print(f"✅ API Key ნაპოვნია (იწყება: {api_key[:5]}...)")

try:
    genai.configure(api_key=api_key)
    
    print("\n🔍 მიმდინარეობს მოდელების სიის ჩამოტვირთვა Google-დან...\n")
    print(f"{'MODEL NAME':<30} | {'INPUT TOKENS':<15} | {'OUTPUT TOKENS':<15}")
    print("-" * 70)

    count = 0
    for m in genai.list_models():
        # ჩვენ გვაინტერესებს მხოლოდ ის მოდელები, რომლებსაც შეუძლიათ ტექსტის გენერაცია (Chat)
        if 'generateContent' in m.supported_generation_methods:
            print(f"{m.name:<30} | {m.input_token_limit:<15} | {m.output_token_limit:<15}")
            count += 1
            
    print("-" * 70)
    print(f"\nსულ ნაპოვნია {count} მოდელი, რომელსაც აქვს ტექსტის გენერაციის ფუნქცია.")
    print("გამოიყენეთ 'MODEL NAME' სვეტში არსებული სახელი (მაგ: gemini-1.5-flash) თქვენს chatbot.py ფაილში.")

except Exception as e:
    print(f"\n❌ შეცდომა: {e}")