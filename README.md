# 🍜 음식 숏폼 대본 생성기

AI가 자동으로 조사하고 팩트체크해서 한국어, 일본어, 영어로 현지인 말투의 숏폼 대본을 작성해주는 웹 애플리케이션입니다.

## ✨ 주요 기능

- **자동 정보 수집**: 키워드만 입력하면 Claude AI가 웹에서 정보를 검색
- **팩트체크**: 수집된 정보를 검증하고 정확한 데이터만 사용
- **3개 언어 대본 생성**: 한국어, 일본어, 영어로 동시 생성
- **현지인 말투**: 각 언어의 자연스러운 슬랭과 표현 사용
- **일관된 스타일**: 예시 대본 스타일을 분석해 동일한 톤앤매너 유지

## 🎯 대본 스타일 특징

### 한국어
- 반말체, 캐주얼한 톤 ("~었음", "~거지", "~했고")
- 빠른 템포와 리듬감
- 인터넷 슬랭 활용 ("초딩", "국룰", "맛잘알")
- 구체적인 숫자와 연도로 신뢰도 확보

### 일본어
- 타메구치(ため口) 캐주얼 톤
- 젊은층이 사용하는 자연스러운 표현
- "マジで", "ヤバい", "神" 등의 슬랭

### 영어
- Conversational, friendly tone
- 네이티브 스피커의 자연스러운 표현
- "literally", "iconic", "legendary" 등 현대적 슬랭

## 🚀 설치 및 실행

### 1. 필수 요구사항
- Python 3.8 이상
- Anthropic API 키

### 2. 설치

```bash
cd food-script-generator

# 가상환경 생성 (선택사항)
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate

# 패키지 설치
pip install -r requirements.txt
```

### 3. API 키 설정

`.env` 파일을 생성하고 API 키를 입력하세요:

```bash
ANTHROPIC_API_KEY=your_api_key_here
```

### 4. 실행

```bash
python app.py
```

브라우저에서 `http://localhost:5000` 접속

## 📖 사용 방법

1. 음식/음료 키워드 입력 (예: "깜찍이소다", "짜파게티", "초코파이")
2. "대본 생성" 버튼 클릭
3. 1-2분 대기 (정보 수집 및 대본 생성)
4. 한국어/일본어/영어 대본 확인
5. 원하는 대본 "복사" 버튼으로 클립보드 복사

## 🏗️ 프로젝트 구조

```
food-script-generator/
├── app.py                 # Flask 서버 + Claude API
├── requirements.txt       # 패키지 의존성
├── .env                   # API 키 (생성 필요)
├── .env.example          # 환경변수 예시
├── templates/
│   └── index.html        # 메인 페이지
├── static/
│   ├── style.css         # 스타일시트
│   └── script.js         # 클라이언트 로직
└── README.md
```

## 🔧 기술 스택

- **Backend**: Flask (Python)
- **AI**: Claude API (Sonnet 4.5)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **스타일**: 그라데이션 UI, 애니메이션 효과

## 📝 대본 예시

### 한국어
> "거북이보다 느린 달팽이가 주인공인 전설의 광고 음료. 1997년 해태음료가 출시한 깜찍이소다는 90년대 초딩들 소풍 필수템이었음. 거북이가 물 웅덩이 밟으면서 달팽이한테 물 튀기자 '아야 방금 뭐가 지나갔냐' '글쎄 워낙 순식간에 일어난 일이라' 이 멘트로 전국이 뒤집혔던 거지..."

## 💡 팁

- 구체적인 제품명을 입력하면 더 정확한 대본이 생성됩니다
- 생성 시간은 보통 1-2분 소요됩니다
- API 사용량에 따라 비용이 발생할 수 있습니다

## ⚠️ 주의사항

- Anthropic API 키가 반드시 필요합니다
- 웹 검색 기능은 지역에 따라 제한될 수 있습니다
- 생성된 대본은 참고용이며, 사실 확인 후 사용을 권장합니다

## 📄 라이선스

MIT License

## 🤝 기여

이슈와 PR은 언제나 환영합니다!

---

**Powered by Claude API** 🤖
