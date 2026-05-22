# T-툰 파이프라인 (T-Toon Automated Pipeline) 🤖🎨

이 프로젝트는 MBTI **T (사고형) 성향의 고유 캐릭터 '강토'**를 주인공으로 한 일상 공감 4컷툰을 생성하는 **CrewAI 멀티 에이전트 협업 시스템**입니다. 구글 **Gemini** 모델에 최적화되어 있으며, **Docker** 컨테이너 환경에서 실행되어 깔끔한 구동이 가능합니다.

---

## 🏗️ 시스템 아키텍처

```
[Agent 1: Trend Finder] ➔ Task 1: 소재 발굴 및 주제 선정
       ↓
[Agent 2: T-Writer]     ➔ Task 2: '강토' 페르소나(ISTP) 대사 & 시나리오 집필
       ↓
[Agent 3: QC & Prompt]  ➔ Task 3: 캐릭터 검수(F성향 배제) 및 영어 이미지 프롬프트 생성 (최종 JSON 반환)
```

### 😐 주인공 캐릭터: 강토 (Kang-To)
* **성격:** 20대 후반 ISTP 이성주의자. 감정적 공감 능력이 의도적으로 결여됨.
* **비주얼 닻(Visual Anchor):**
  * `Minimalist 2D vector flat illustration, simple chibi line art, clean lines, solid color background`
  * 검은색 숏 레이어드 헤어, 사각 뿔테안경 (`transparent square-rimmed glasses`), 회색 후드티 (`grey hoodie`), 무표정한 일자 입 (`neutral expression with a straight line mouth 😐`).

---

## 🛠️ 준비 사항

이 프로젝트는 **Docker**를 통해 빌드 및 실행되므로, 로컬 머신에 **Docker Desktop**이 설치되어 실행 중이어야 합니다.

- **[Docker Desktop 다운로드](https://www.docker.com/products/docker-desktop/)**

---

## 🚀 사용법 및 실행 안내

### 1. 환경 변수 설정
프로젝트 루트 폴더의 `.env` 파일에 발급받으신 **Google Gemini API Key**를 추가합니다.

```bash
# .env 파일 편집
GEMINI_API_KEY=AIzaSy... (실제 발급받은 키를 붙여넣으세요)
```

### 2. 컨테이너 빌드 및 실행
터미널(PowerShell 또는 CMD)에서 다음 명령어를 입력하여 파이프라인을 실행합니다:

```powershell
docker-compose up --build
```

### 3. 결과 확인
* 실행이 완료되면 콘솔 화면에 생성된 만화의 **에피소드 제목, 소재, 컷별 연출 및 대사, 그리고 이미지 프롬프트**가 깔끔하게 출력됩니다.
* 동시에 컨테이너의 내부 결과물이 호스트의 `output/` 디렉토리와 마운트되어 있어, 로컬 PC의 `output/t_toon_YYYYMMDD_HHMMSS.json` 경로에 자동으로 JSON 데이터가 영구 저장됩니다.

---

## 📁 파일 구조

```
imgDev/
├── .env.template          # 환경 변수 템플릿
├── .env                   # 실제 사용할 환경 변수 (Gemini API Key 입력)
├── requirements.txt       # 파이썬 의존성 패키지 리스트
├── Dockerfile             # 도커 빌드 설정
├── docker-compose.yml     # 도커 컴포즈 실행 및 볼륨 연동 설정
├── main.py                # 실행 진입점 (결과 가공 및 저장)
└── src/
    ├── __init__.py
    ├── config.py          # Gemini 모델 연동 설정
    ├── schemas.py         # 출력 데이터 Pydantic 규격 정의
    ├── agents.py          # 3명의 CrewAI 에이전트 상세 선언
    ├── tasks.py           # 3단계의 순차적 작업 흐록 정의
    └── crew.py            # 에이전트와 태스크의 Sequential 오케스트레이션
```
