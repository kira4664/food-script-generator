# Render 배포 가이드

이 문서는 Render에서 무료로 앱을 배포하는 방법을 설명합니다.

## 사전 준비

1. GitHub 계정 (https://github.com)
2. Render 계정 (https://render.com)
3. API 키 3개:
   - Anthropic API Key
   - Google API Key
   - Google Custom Search Engine ID

---

## 1단계: Git 저장소 생성

### 로컬에서 Git 초기화

```bash
cd food-script-generator

# Git 초기화
git init

# 파일 추가
git add .

# 커밋
git commit -m "Initial commit: 음식 숏폼 대본 생성기"
```

### GitHub에 저장소 생성

1. GitHub (https://github.com)에 로그인
2. 오른쪽 상단 `+` 클릭 → `New repository`
3. Repository 이름: `food-script-generator` (또는 원하는 이름)
4. Public 또는 Private 선택
5. `Create repository` 클릭

### GitHub에 푸시

```bash
# GitHub 저장소 연결 (YOUR-USERNAME을 본인 GitHub 아이디로 변경)
git remote add origin https://github.com/YOUR-USERNAME/food-script-generator.git

# 푸시
git branch -M main
git push -u origin main
```

---

## 2단계: Render 설정

### Render 계정 생성

1. https://render.com 접속
2. `Get Started` 클릭
3. GitHub 계정으로 로그인

### 새 Web Service 생성

1. Render 대시보드에서 `New +` 클릭
2. `Web Service` 선택
3. GitHub 저장소 연결:
   - `Connect GitHub` 클릭
   - `food-script-generator` 저장소 선택
   - `Connect` 클릭

### 설정 입력

다음과 같이 입력:

- **Name**: `food-script-generator` (원하는 이름)
- **Region**: `Singapore` (한국과 가장 가까움)
- **Branch**: `main`
- **Runtime**: `Python 3`
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

### 환경 변수 설정 (매우 중요!)

아래로 스크롤해서 **Environment Variables** 섹션에서 다음 3개를 추가:

1. `ANTHROPIC_API_KEY`
   - Value: (본인의 Anthropic API 키 입력)

2. `GOOGLE_API_KEY`
   - Value: (본인의 Google API 키 입력)

3. `GOOGLE_CSE_ID`
   - Value: (본인의 Google CSE ID 입력)

**참고:** API 키는 로컬의 `.env` 파일에서 확인할 수 있습니다.

### 인스턴스 타입 선택

- **Instance Type**: `Free` 선택
  - 주의: 무료 플랜은 15분 동안 요청이 없으면 슬립 모드로 전환됩니다
  - 첫 요청 시 약 30초 정도 걸릴 수 있습니다

### 배포 시작

1. `Create Web Service` 클릭
2. 배포 시작 (약 5-10분 소요)
3. 로그에서 "Build successful" 확인
4. "Your service is live" 메시지 확인

---

## 3단계: 접속 및 테스트

배포가 완료되면 다음 URL로 접속 가능:

```
https://food-script-generator.onrender.com
```

(실제 URL은 Render 대시보드에서 확인)

### 주의사항

1. **무료 플랜 제한**:
   - 15분 비활성 시 슬립 모드
   - 첫 로딩 시 30초~1분 소요
   - 월 750시간 무료 (충분함)

2. **API 사용량**:
   - Anthropic API와 Google API는 사용량에 따라 과금됩니다
   - 사용량을 주기적으로 확인하세요

3. **보안**:
   - API 키는 절대 코드에 직접 입력하지 마세요
   - 환경 변수로만 관리하세요

---

## 4단계: 업데이트 배포

코드를 수정한 후 업데이트하려면:

```bash
# 변경사항 커밋
git add .
git commit -m "업데이트 내용 설명"

# GitHub에 푸시
git push

# Render가 자동으로 새 버전 배포 (약 5분 소요)
```

---

## 문제 해결

### 배포 실패 시

1. Render 대시보드에서 `Logs` 확인
2. 오류 메시지 확인
3. `requirements.txt` 파일 확인
4. 환경 변수 설정 확인

### 앱이 느릴 때

- 무료 플랜의 슬립 모드 때문입니다
- 유료 플랜($7/월)으로 업그레이드하면 해결됩니다

### API 키 오류

1. Render 대시보드 → 서비스 선택
2. `Environment` 탭
3. 환경 변수 값 재확인
4. 수정 후 `Save Changes` 클릭
5. 서비스 자동 재시작

---

## 추가 정보

- Render 문서: https://render.com/docs
- Flask 배포 가이드: https://render.com/docs/deploy-flask
- 문제 발생 시: https://render.com/docs/troubleshooting

배포 성공을 기원합니다! 🚀
