from flask import Flask, render_template, request, jsonify
import anthropic
import os
from dotenv import load_dotenv
import json
from googleapiclient.discovery import build
import requests
from bs4 import BeautifulSoup
import time
import sys

load_dotenv()

app = Flask(__name__)
app.logger.setLevel('DEBUG')
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

# Google Custom Search API 설정
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")
GOOGLE_CSE_ID = os.environ.get("GOOGLE_CSE_ID")

# 대본 스타일 프롬프트
SCRIPT_STYLE_PROMPT = """당신은 음식 관련 숏폼 대본 작가입니다.

**스타일 특징:**
- 반말체, 캐주얼하고 친근한 톤
- "~었음", "~거지", "~했고" 같은 건조한 종결어 사용
- 빠른 템포, 끊어치기 스타일로 리듬감 있게
- 인터넷 슬랭과 신조어 자연스럽게 활용
- 구체적인 숫자와 연도로 신뢰감 부여
- 당시 문화와 추억을 생생하게 묘사
- 마지막은 개인적 감상으로 감성 터치

**구조:**
1. 후킹 인트로 (독특한 특징이나 반전으로 시작)
2. 제품/음식 소개 + 시대 배경
3. 구체적인 에피소드나 광고 내용
4. 제품 특징 (맛, 패키지, 가격 등)
5. 상업적 성공 또는 사회적 영향
6. 현재 상태 + 감성 마무리

**예시 참고:**
"거북이보다 느린 달팽이가 주인공인 전설의 광고 음료. 1997년 해태음료가 출시한 깜찍이소다는 90년대 초딩들 소풍 필수템이었음. 거북이가 물 웅덩이 밟으면서 달팽이한테 물 튀기자 '아야 방금 뭐가 지나갔냐' '글쎄 워낙 순식간에 일어난 일이라' 이 멘트로 전국이 뒤집혔던 거지. 클레이메이션 광고에 깜찍이 깜찍이 깜찍이 CM송까지 완벽했고 둘리소다처럼 판권 빌려온 게 아니라 오리지널 캐릭터로 만든 최초 히트작이라 의미가 더 컸음. 근데 여기서 천재적인 건 수류탄 모양 245ml 용기임. 초딩들이 다 마시고 수류탄 투척 놀이하면서 노는 게 국룰이었는데 이게 마케팅 대박 친 거. 200ml 소형캔도 음료 최초로 개발해서 초등학생들 부담 없이 먹게 만들었고 앵두 체리 포도 섞은 복합 과즙에 탄산 적게 넣어 부드러운 맛이 특징. 98년 매출 300억 찍으면서 월 30억씩 꾸준히 팔렸고 게임 아이스바 껌까지 캐릭터 확장했음. 2008년 단종됐다가 무탄산으로 부활했지만 결국 재단종. 맛잘알들은 지금도 그 수류탄 병 던지며 놀던 추억 못 잊음. 아, 오늘은 응답하라 1997 다시 봐야겠다."

**분량:** 30-60초 분량 (약 100-200자)
"""

KOREAN_PROMPT = SCRIPT_STYLE_PROMPT

JAPANESE_PROMPT = """あなたは食べ物関連のショート動画台本ライターです。

**スタイルの特徴:**
- カジュアルで親しみやすいタメ口調
- "〜だった", "〜なんだよ", "〜んです", "〜わけ" などの自然な話し言葉
- テンポよく、リズミカルな文体
- "マジで", "ヤバい", "神", "エグい", "ガチ" などの若者言葉を自然に活用
- 具体的な数字や年代で信頼感を与える
- 当時の文化や思い出を生き生きと描写
- 最後は個人的な感想で感情的なタッチ

**構造:**
1. フック導入（ユニークな特徴や意外性でスタート）
2. 商品/料理紹介 + 時代背景
3. 具体的なエピソードやCM内容
4. 商品の特徴（味、パッケージ、価格など）
5. 商業的成功または社会的影響
6. 現在の状態 + エモい締め

**分量:** 30-60秒分（約100-200文字）

**重要:** 日本人が実際に使う自然な日本語表現を使用してください。直訳ではなく、日本の文化やスラングを反映した台本を作成してください。
"""

ENGLISH_PROMPT = """You are a food-related short-form video scriptwriter.

**Style characteristics:**
- Casual, conversational tone (like talking to a friend)
- Use past tense storytelling with rhythm and flow
- Internet slang and modern expressions naturally integrated
- Concrete numbers and dates for credibility
- Vivid descriptions of cultural moments and nostalgia
- End with personal touch or emotional finish

**Structure:**
1. Hook intro (unique feature or plot twist to start)
2. Product/food introduction + era context
3. Specific episodes or advertisement content
4. Product features (taste, packaging, price, etc.)
5. Commercial success or social impact
6. Current status + emotional ending

**Length:** 30-60 seconds worth (approximately 100-200 characters in English)

**Important:** Use natural expressions that native English speakers actually use. Include slang like "literally", "iconic", "legendary", "insane", "lowkey", "straight up" etc. Make it sound authentic, not translated.
"""


def google_search(query, num_results=5):
    """Google Custom Search API로 검색"""
    try:
        if not GOOGLE_API_KEY or not GOOGLE_CSE_ID:
            print("API 키 또는 CSE ID가 설정되지 않음")
            return []

        service = build("customsearch", "v1", developerKey=GOOGLE_API_KEY)

        # 먼저 한국어 우선 검색 시도
        try:
            result = service.cse().list(q=query, cx=GOOGLE_CSE_ID, num=num_results, lr='lang_ko').execute()
        except Exception as e:
            print(f"한국어 검색 실패, 일반 검색 시도: {e}")
            # 언어 제한 없이 재시도
            result = service.cse().list(q=query, cx=GOOGLE_CSE_ID, num=num_results).execute()

        search_results = []
        if 'items' in result:
            for item in result['items']:
                search_results.append({
                    'title': item.get('title', ''),
                    'link': item.get('link', ''),
                    'snippet': item.get('snippet', '')
                })
        else:
            print(f"검색 결과 없음 (쿼리: {query})")

        return search_results
    except Exception as e:
        print(f"Google Search Error: {e}")
        import traceback
        traceback.print_exc()
        return []


def fetch_webpage_content(url, max_chars=4000):
    """웹페이지 전체 내용을 가져옴 (Rate Limit 고려)"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=15)
        response.encoding = response.apparent_encoding

        soup = BeautifulSoup(response.text, 'lxml')

        # 불필요한 태그 제거
        for tag in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe']):
            tag.decompose()

        # 텍스트 추출
        text = soup.get_text(separator='\n', strip=True)

        # 빈 줄 제거 및 길이 제한
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        content = '\n'.join(lines)

        # 최대 길이 제한
        if len(content) > max_chars:
            content = content[:max_chars] + "..."

        return content
    except Exception as e:
        print(f"페이지 가져오기 실패 ({url}): {e}")
        return None


def search_food_info(keyword):
    """키워드로 음식 관련 정보 검색 및 팩트체크 (모든 검색 결과 스크래핑)"""
    try:
        app.logger.info(f"=== 검색 시작: {keyword} ===")
        sys.stdout.flush()

        # 1단계: 여러 검색 쿼리 시도 (폴백 전략)
        search_queries = [
            f'{keyword}',  # 가장 기본적인 검색
            f'{keyword} 음식 제품',  # 음식/제품 추가
            f'{keyword} 브랜드 역사',  # 브랜드/역사
            f'{keyword} 출시 특징',  # 출시/특징
        ]

        search_results = []
        for idx, search_query in enumerate(search_queries):
            app.logger.info(f"검색 시도 {idx+1}/{len(search_queries)}: {search_query}")
            sys.stdout.flush()

            results = google_search(search_query, num_results=7)

            if results:
                search_results = results
                app.logger.info(f"✓ 검색 성공! 결과 수: {len(search_results)}개")
                sys.stdout.flush()
                break
            else:
                app.logger.warning(f"✗ 검색 결과 없음, 다음 쿼리 시도...")
                sys.stdout.flush()

        if not search_results:
            app.logger.warning("모든 검색 쿼리 실패!")
            sys.stdout.flush()

        # 검색 결과가 없으면 Claude의 지식으로만 처리
        if not search_results:
            app.logger.warning("검색 결과 없음! Claude 기존 지식으로 처리")
            sys.stdout.flush()
            search_text = "검색 결과를 찾을 수 없어 기존 지식을 바탕으로 작성합니다."
        else:
            # 2단계: 모든 검색 결과의 전체 페이지 내용 가져오기
            search_text = f"=== 웹 검색 결과 ({len(search_results)}개 출처의 전체 내용) ===\n\n"

            successful_scrapes = 0
            for i, result in enumerate(search_results, 1):
                search_text += f"\n{'='*80}\n"
                search_text += f"출처 #{i}: {result['title']}\n"
                search_text += f"URL: {result['link']}\n"
                search_text += f"요약: {result['snippet']}\n"
                search_text += f"{'='*80}\n\n"

                # 전체 페이지 내용 가져오기
                app.logger.info(f"[{i}/{len(search_results)}] 스크래핑 중: {result['link']}")
                sys.stdout.flush()

                full_content = fetch_webpage_content(result['link'])

                if full_content:
                    search_text += f"[전체 페이지 내용]\n{full_content}\n\n"
                    successful_scrapes += 1
                    app.logger.info(f"  ✓ 성공 ({len(full_content)}자)")
                else:
                    search_text += "[페이지를 가져올 수 없음]\n\n"
                    app.logger.warning(f"  ✗ 실패")

                sys.stdout.flush()

                # 서버 부하 방지를 위한 지연
                time.sleep(0.3)

            app.logger.info(f"✓ 총 {len(search_results)}개 중 {successful_scrapes}개 페이지 스크래핑 완료")
            sys.stdout.flush()

        # 3단계: Claude에게 교차 검증 및 정보 정리 요청
        app.logger.info("Claude API 호출 중...")
        sys.stdout.flush()

        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=3000,
            messages=[{
                "role": "user",
                "content": f"""음식 키워드: "{keyword}"

아래는 실제 웹에서 수집한 여러 출처의 전체 페이지 내용입니다:

{search_text}

**중요 지침:**
- 반드시 위의 웹 검색 결과에서 "{keyword}"에 대한 정보만 추출하세요
- 각 출처를 하나씩 읽으면서 "{keyword}"와 관련된 내용만 추출하세요
- 관련 없는 출처는 무시하고, 관련 있는 출처만 사용하세요
- 자신의 기존 지식이 아닌 위의 웹 검색 결과에 명시된 내용만 사용하세요
- 추측이나 일반적인 설명은 절대 쓰지 마세요

위의 여러 출처를 **엄격하게 교차 검증**하여 다음 내용을 정확하게 정리해주세요:

1. 정식 명칭 및 출시 연도
2. 제조사/브랜드
3. 주요 특징 (맛, 패키지, 가격 등)
4. 유명한 광고나 마케팅 사례
5. 판매 실적이나 사회적 영향
6. 현재 상태 (판매 중, 단종 등)
7. 재미있는 에피소드나 문화적 의미

**필수 형식:**
각 정보마다 반드시 다음 형식으로 작성하세요:
- 정보 내용 [출처: 출처 #번호]

예시:
- 2005년 CJ푸드빌에서 출시 [출처: #1, #3]
- 2023년 기준 전국 70개 매장 운영 [출처: #2]
- 일부 매장 폐점 (정확한 수치 확인 불가) [출처: #5]

**교차 검증 규칙 (매우 중요!):**
- 2개 이상의 출처에서 일치하는 정보만 "확인됨"으로 표기하세요
- 여러 출처(#1, #2 등)에서 일치하는 정보는 출처 번호를 모두 표기하세요
- 한 출처에만 있는 정보는 반드시 "(단일 출처 - 미확인)"을 추가하세요
- 출처마다 다른 정보(예: 숫자가 다름)가 있다면 모든 버전을 나열하고 각각 출처를 표기하세요
- 구체적인 연도, 숫자, 고유명사는 출처를 반드시 명시하세요
- 웹 검색 결과에 없는 정보는 절대 쓰지 마세요
- 정보가 없으면 "정보 없음" 또는 "확인 불가"라고 표시하세요
- 마지막에 "검증된 출처 목록"을 추가해서 실제로 "{keyword}"에 대한 정보가 있었던 출처만 나열하세요"""
            }]
        )

        # 출처 정보 추가
        app.logger.info("Claude 응답 받음, 출처 정보 추가 중...")
        sys.stdout.flush()

        source_summary = "\n\n" + "="*80 + "\n"
        source_summary += "📚 검색된 출처 목록:\n"
        source_summary += "="*80 + "\n"
        for i, result in enumerate(search_results, 1):
            source_summary += f"출처 #{i}: {result['title']}\n"
            source_summary += f"         {result['link']}\n\n"

        final_result = message.content[0].text + source_summary
        app.logger.info(f"=== 검색 완료! 최종 결과 길이: {len(final_result)}자 ===")
        sys.stdout.flush()

        return final_result
    except Exception as e:
        app.logger.error(f"검색 중 오류 발생: {str(e)}")
        sys.stdout.flush()
        return f"검색 중 오류 발생: {str(e)}"


def generate_script(keyword, research_data, language="korean"):
    """대본 생성"""

    if language == "korean":
        system_prompt = KOREAN_PROMPT
        instruction = f"""음식 키워드: "{keyword}"

아래 조사 자료를 바탕으로 한국어 숏폼 대본을 작성해주세요:

{research_data}

**중요 지침 (절대 지켜야 함!):**
- 반드시 위의 조사 자료에 있는 구체적인 정보만 사용하세요:
  * 연도 (예: 1990년, 2005년) → 조사 자료에 명시된 연도만 사용
  * 제조사/브랜드 (예: 해태음료, CJ) → 조사 자료에 나온 이름만 사용
  * 숫자 (예: 매출 300억, 70개 매장) → 조사 자료에 나온 숫자만 사용
  * 구체적인 에피소드 (광고 내용, 사건 등) → 조사 자료에 있는 것만 사용
  * 특징 (맛, 패키지 등) → 조사 자료에 설명된 것만 사용
- 자신의 일반적인 지식이나 추측은 절대 쓰지 마세요
- 조사 자료에 정보가 부족하면 대본을 짧게 쓰더라도 확인된 사실만 사용하세요
- 애매한 표현(아마도, 추정, ~인 것 같다)은 절대 쓰지 마세요
- 조사 자료에서 여러 출처가 일치하는 정보를 우선적으로 사용하세요

위 스타일을 정확히 따라 작성하되, 자연스럽고 생동감 있게 써주세요."""

    elif language == "japanese":
        system_prompt = JAPANESE_PROMPT
        instruction = f"""食べ物キーワード: "{keyword}"

以下の調査資料をもとに、日本語のショート動画台本を作成してください:

{research_data}

**重要な指示（絶対に守ること！）:**
- 必ず上記の調査資料にある具体的な情報のみを使用してください：
  * 年代（例：1990年、2005年）→ 調査資料に明記された年代のみ使用
  * メーカー/ブランド（例：ハイト飲料、CJ）→ 調査資料に出た名前のみ使用
  * 数字（例：売上300億、70店舗）→ 調査資料に出た数字のみ使用
  * 具体的なエピソード（広告内容、事件など）→ 調査資料にあるもののみ使用
  * 特徴（味、パッケージなど）→ 調査資料に説明されたもののみ使用
- 自分の一般的な知識や推測は絶対に使わないでください
- 調査資料に情報が不足している場合は、台本を短くしても確認された事実のみを使用してください
- 曖昧な表現（おそらく、推定、〜だと思う）は絶対に使わないでください
- 調査資料で複数の出典が一致する情報を優先的に使用してください

上記のスタイルに従って、自然で生き生きとした台本を書いてください。"""

    else:  # english
        system_prompt = ENGLISH_PROMPT
        instruction = f"""Food keyword: "{keyword}"

Based on the research data below, write an English short-form video script:

{research_data}

**Important Instructions (MUST FOLLOW!):**
- You MUST use ONLY specific information from the research data above:
  * Years (e.g., 1990, 2005) → Use ONLY years stated in the research data
  * Manufacturers/Brands (e.g., Haitai Beverage, CJ) → Use ONLY names mentioned in the data
  * Numbers (e.g., $300M revenue, 70 stores) → Use ONLY numbers from the data
  * Specific episodes (ads, events, etc.) → Use ONLY what's in the data
  * Features (taste, packaging, etc.) → Use ONLY what's described in the data
- NEVER use your general knowledge or make assumptions
- If research data is limited, write a shorter script but use ONLY confirmed facts
- NEVER use vague expressions (probably, estimated, seems like, etc.)
- Prioritize information that appears in multiple sources from the research data

Follow the style above and write naturally and vividly."""

    try:
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1500,
            system=system_prompt,
            messages=[{
                "role": "user",
                "content": instruction
            }]
        )
        return message.content[0].text
    except Exception as e:
        return f"대본 생성 중 오류 발생: {str(e)}"


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/generate', methods=['POST'])
def generate():
    try:
        data = request.json
        keyword = data.get('keyword', '')

        if not keyword:
            return jsonify({'error': '키워드를 입력해주세요'}), 400

        # 1단계: 정보 검색
        research_data = search_food_info(keyword)

        # 2단계: 3개 언어로 대본 생성
        korean_script = generate_script(keyword, research_data, "korean")
        japanese_script = generate_script(keyword, research_data, "japanese")
        english_script = generate_script(keyword, research_data, "english")

        return jsonify({
            'success': True,
            'keyword': keyword,
            'research': research_data,
            'scripts': {
                'korean': korean_script,
                'japanese': japanese_script,
                'english': english_script
            }
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Render 배포 시 포트를 환경 변수에서 가져옴
    port = int(os.environ.get('PORT', 5000))
    # 로컬 개발 시에만 debug=True
    is_production = os.environ.get('RENDER') is not None
    app.run(host='0.0.0.0', port=port, debug=not is_production)
