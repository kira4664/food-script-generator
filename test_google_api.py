from googleapiclient.discovery import build
from dotenv import load_dotenv
import os

load_dotenv()

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID")

print(f"API Key: {GOOGLE_API_KEY[:20]}... (length: {len(GOOGLE_API_KEY) if GOOGLE_API_KEY else 0})")
print(f"CSE ID: {GOOGLE_CSE_ID}")
print("\n검색 테스트 시작...\n")

try:
    service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)
    result = service.cse().list(
        q="민들레영토 망한이유",
        cx=GOOGLE_CSE_ID,
        num=5,
        lr='lang_ko'
    ).execute()

    print(f"검색 성공! 결과 수: {result.get('searchInformation', {}).get('totalResults', 0)}")

    if 'items' in result:
        print(f"\n실제 받은 항목 수: {len(result['items'])}\n")
        for i, item in enumerate(result['items'], 1):
            print(f"{i}. {item['title']}")
            print(f"   {item['link']}")
            print(f"   {item['snippet'][:100]}...")
            print()
    else:
        print("검색 결과 항목이 없습니다.")
        print(f"응답 내용: {result}")

except Exception as e:
    print(f"에러 발생: {type(e).__name__}")
    print(f"에러 내용: {str(e)}")
