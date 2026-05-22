# 🍏 강티툰 맥북(macOS) 실행 & 자동화 가이드라인

본 문서는 Windows 업무용 PC에서 개발된 하마 **강티**의 4컷툰 생성 프로젝트(`imgDev`)를 개인용 맥북(macOS)으로 이관하여 즉시 구동하고, 매일 자동 예약 실행(crontab)을 등록하기 위한 원스톱 가이드입니다.

---

## 📂 1. 맥북 이관 및 준비 사항

가장 먼저 윈도우 PC의 `imgDev` 폴더에서 불필요한 용량만 차지하는 가상환경 폴더(`.venv`)를 제외한 핵심 파일들을 맥북으로 복사합니다.

### ⚠️ 복사 추천 폴더 구조
```text
imgDev/
├── src/
│   ├── agents.py
│   ├── tasks.py
│   └── character_sheet.json      # 강티 캐릭터의 영구 디자인 닻
├── output/                        # 생성된 고품질 한글 웹툰 파일들이 저장되는 곳
├── .env                           # 본인의 Gemini API Key 입력 파일
├── generate_hippo_4cut_grid.py    # 4컷 분할 툰 생성기
├── local_run.py                   # 자동 스토리+툰 생성기
├── requirements.txt               # 설치 라이브러리 목록
└── README_macOS.md                # 본 가이드 문서
```

---

## 🚀 2. 맥북 터미널 환경 구축 (1분 소요)

맥북의 **터미널(Terminal)** 앱을 실행한 뒤, 아래 명령어를 한 줄씩 차례대로 복사하여 실행합니다.

```bash
# 1. 압축을 푼 프로젝트 폴더 경로로 이동 (사용자 경로에 맞게 cd 명령 입력)
cd ~/Desktop/imgDev

# 2. 맥북 전용 가상환경(.venv) 생성
python3 -m venv .venv

# 3. 가상환경 활성화 (활성화되면 터미널 좌측에 (.venv) 표시가 나타납니다)
source .venv/bin/activate

# 4. 필수 라이브러리 일괄 설치
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 🎨 3. 웹툰 생성기 작동 및 테스트

가상환경이 켜진 상태에서 아래 명령어를 실행하여 웹툰이 정상 생성되는지 검증합니다.

### ① 4분할 격자형 툰 즉시 생성 테스트
```bash
python generate_hippo_4cut_grid.py
```
* **결과물**: `output/kang_ti_4cut_grid.png` 파일이 정상적으로 생성됩니다.
* **새 스토리 만들기**: `generate_hippo_4cut_grid.py` 파일 내의 `panels` 상세 묘사를 변경하고 `seed_val` 숫자를 바꾸면 2화, 3화가 생성됩니다.

### ② 무한 시나리오 자동 생성 테스트 (Gemini API 필요)
* `.env` 파일에 유효한 Gemini API Key를 저장한 뒤 아래 명령을 실행합니다.
```bash
python local_run.py
```
* **결과물**: AI 에이전트가 새롭고 창의적인 일상 에피소드를 스스로 창작하여 4분할 웹툰으로 자동 렌더링하고 `output/` 폴더에 누적 저장합니다.

---

## ⏰ 4. 매일 아침 9시 자동 생성 예약 (crontab 스케줄링)

맥북에 내장된 유닉스 스케줄러인 **크론탭(crontab)**을 활용하여 매일 아침 자동으로 툰이 배달되도록 세팅합니다.

### ① 실행 쉘 스크립트 작성
프로젝트 폴더 내에 `run_daily.sh`라는 새 파일을 생성하고 아래 코드를 작성합니다:
```bash
#!/bin/bash
cd ~/Desktop/imgDev
source .venv/bin/activate
python local_run.py >> daily_run_log.txt 2>&1
```

### ② 실행 권한 부여 (터미널에 입력)
```bash
chmod +x run_daily.sh
```

### ③ 크론탭 스케줄러 등록
1. 터미널에 아래 명령을 입력하여 크론탭 설정 편집기를 엽니다:
   ```bash
   crontab -e
   ```
2. 키보드 영문 **`i`**를 누르면 하단에 `-- INSERT --` 모드가 활성화됩니다.
3. 아래의 매일 오전 9시 예약 규칙 한 줄을 복사하여 붙여넣습니다:
   ```bash
   0 9 * * * /bin/bash ~/Desktop/imgDev/run_daily.sh
   ```
4. 붙여넣은 뒤, 키보드 **`ESC`** 키를 누릅니다.
5. **`:wq`**를 차례대로 타이핑하고 **`Enter`** 키를 눌러 저장 후 정상 종료합니다.

### 📈 작동 결과 로그 확인
* 크론탭 등록 완료 시, 매일 아침 9시마다 자동으로 백그라운드 구동되어 `daily_run_log.txt`에 작동 타임스탬프와 성공 결과가 누적 기록됩니다.
