from googleapiclient.discovery import build
from dotenv import load_dotenv
import os
import sys

load_dotenv()

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID")

print(f"API Key: {GOOGLE_API_KEY[:20]}...")
print(f"CSE ID: {GOOGLE_CSE_ID}")
print("\n검색 테스트: '빕스 점포수 줄어든 이유'\n")

try:
    service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)
    result = service.cse().list(
        q="빕스 점포수 줄어든 이유",
        cx=GOOGLE_CSE_ID,
        num=10,
        lr='lang_ko'
    ).execute()

    print(f"검색 성공!")
    print(f"총 결과 수: {result.get('searchInformation', {}).get('totalResults', 0)}")

    if 'items' in result:
        print(f"\n받은 항목 수: {len(result['items'])}\n")
        for i, item in enumerate(result['items'], 1):
            print(f"{i}. {item['title']}")
            print(f"   {item['link']}")
            print(f"   {item['snippet'][:100]}...")
            print()
    else:
        print("\n항목이 없습니다!")
        print(f"응답: {result}")

except Exception as e:
    print(f"에러: {e}")
    sys.exit(1)
