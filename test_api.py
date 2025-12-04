"""Google Custom Search API 테스트"""
import os
from dotenv import load_dotenv
from googleapiclient.discovery import build

load_dotenv()

GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID")

print("=" * 80)
print("Google Custom Search API 테스트")
print("=" * 80)
print(f"API Key: {GOOGLE_API_KEY[:20]}..." if GOOGLE_API_KEY else "API Key: 없음")
print(f"CSE ID: {GOOGLE_CSE_ID}")
print("=" * 80)

# 테스트 쿼리들
test_queries = [
    "미스터피자",
    "미스터피자 망한 이유",
    "미스터피자 브랜드 역사",
]

for query in test_queries:
    print(f"\n[테스트] 쿼리: {query}")
    print("-" * 80)

    try:
        service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)

        # 먼저 한국어로 시도
        try:
            result = service.cse().list(q=query, cx=GOOGLE_CSE_ID, num=5, lr='lang_ko').execute()
            print(f"[OK] 한국어 검색 성공")
        except Exception as e:
            print(f"[FAIL] 한국어 검색 실패: {e}")
            # 언어 제한 없이 재시도
            result = service.cse().list(q=query, cx=GOOGLE_CSE_ID, num=5).execute()
            print(f"[OK] 일반 검색 성공")

        if 'items' in result:
            print(f"검색 결과: {len(result['items'])}개")
            for i, item in enumerate(result['items'][:3], 1):
                print(f"\n  {i}. {item.get('title', '')}")
                print(f"     {item.get('link', '')}")
                print(f"     {item.get('snippet', '')[:100]}...")
        else:
            print("검색 결과 없음")
            print(f"응답: {result}")

    except Exception as e:
        print(f"[ERROR] 오류 발생: {e}")
        import traceback
        traceback.print_exc()

print("\n" + "=" * 80)
print("테스트 완료")
print("=" * 80)
