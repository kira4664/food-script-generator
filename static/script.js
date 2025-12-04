let currentScripts = {};

// Enter 키 입력 처리
document.addEventListener('DOMContentLoaded', () => {
    const input = document.getElementById('keyword-input');
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            generateScript();
        }
    });

    // 포커스
    input.focus();
});

async function generateScript() {
    const keyword = document.getElementById('keyword-input').value.trim();

    if (!keyword) {
        showError('키워드를 입력해주세요');
        return;
    }

    // UI 초기화
    hideError();
    hideResults();
    showLoading();
    disableButton();

    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ keyword })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || '대본 생성 실패');
        }

        // 결과 저장
        currentScripts = data.scripts;

        // 결과 표시
        displayResults(data);

    } catch (error) {
        showError('오류가 발생했습니다: ' + error.message);
    } finally {
        hideLoading();
        enableButton();
    }
}

function displayResults(data) {
    // 조사 자료 표시
    document.getElementById('research-content').textContent = data.research;

    // 한국어 대본
    const koreanScript = data.scripts.korean;
    document.getElementById('korean-script').textContent = koreanScript;
    document.getElementById('korean-count').textContent =
        `${koreanScript.length}자 (약 ${Math.round(koreanScript.length / 3)}초)`;

    // 일본어 대본
    const japaneseScript = data.scripts.japanese;
    document.getElementById('japanese-script').textContent = japaneseScript;
    document.getElementById('japanese-count').textContent =
        `${japaneseScript.length}文字 (約${Math.round(japaneseScript.length / 3)}秒)`;

    // 영어 대본
    const englishScript = data.scripts.english;
    document.getElementById('english-script').textContent = englishScript;
    document.getElementById('english-count').textContent =
        `${englishScript.length} chars (≈${Math.round(englishScript.split(' ').length / 2.5)}sec)`;

    // 결과 섹션 표시
    showResults();

    // 결과로 스크롤
    setTimeout(() => {
        document.getElementById('results').scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }, 300);
}

function copyScript(language) {
    const scriptMap = {
        'korean': currentScripts.korean,
        'japanese': currentScripts.japanese,
        'english': currentScripts.english
    };

    const script = scriptMap[language];

    if (!script) {
        showError('복사할 대본이 없습니다');
        return;
    }

    // 클립보드에 복사
    navigator.clipboard.writeText(script).then(() => {
        // 버튼 텍스트 변경
        const btn = event.target;
        const originalText = btn.textContent;
        btn.textContent = '✓ 복사됨!';
        btn.style.background = '#10b981';

        setTimeout(() => {
            btn.textContent = originalText;
            btn.style.background = '';
        }, 2000);
    }).catch(err => {
        showError('복사 실패: ' + err.message);
    });
}

function showLoading() {
    document.getElementById('loading').style.display = 'block';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showResults() {
    document.getElementById('results').style.display = 'block';
}

function hideResults() {
    document.getElementById('results').style.display = 'none';
}

function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = message;
    errorDiv.style.display = 'block';

    // 3초 후 자동 숨김
    setTimeout(() => {
        hideError();
    }, 5000);
}

function hideError() {
    document.getElementById('error').style.display = 'none';
}

function disableButton() {
    const btn = document.getElementById('generate-btn');
    btn.disabled = true;
    btn.querySelector('.btn-text').style.display = 'none';
    btn.querySelector('.btn-loading').style.display = 'inline';
}

function enableButton() {
    const btn = document.getElementById('generate-btn');
    btn.disabled = false;
    btn.querySelector('.btn-text').style.display = 'inline';
    btn.querySelector('.btn-loading').style.display = 'none';
}
