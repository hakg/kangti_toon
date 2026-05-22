import os
import json
import urllib.parse
import urllib.request
import time
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai

def compile_2x2_grid(timestamp):
    print("\n" + "=" * 75)
    print("🧩 [Step 5/5] 4컷 만화 이미지 2x2 그리드 콜라주 자동 생성 중...")
    print("=" * 75)
    
    try:
        from PIL import Image
    except ImportError:
        import subprocess
        import sys
        print("📦 Pillow 라이브러리가 없습니다. 자동 설치를 진행합니다...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
        from PIL import Image
        
    cuts_paths = [
        f"output/t_toon_{timestamp}_cut_1.png",
        f"output/t_toon_{timestamp}_cut_2.png",
        f"output/t_toon_{timestamp}_cut_3.png",
        f"output/t_toon_{timestamp}_cut_4.png"
    ]
    
    # 모든 컷 파일이 존재하는지 확인
    missing = [p for p in cuts_paths if not os.path.exists(p)]
    if missing:
        print(f"⚠️ 일부 컷 파일이 누락되어 2x2 그리드 병합을 건너뜁니다: {missing}")
        return None
        
    try:
        # 4개 이미지 불러오기
        img1 = Image.open(cuts_paths[0])
        img2 = Image.open(cuts_paths[1])
        img3 = Image.open(cuts_paths[2])
        img4 = Image.open(cuts_paths[3])
        
        # 1컷 크기 기준 설정 (1024x1024 가정)
        w, h = img1.size
        divider = 40  # 중앙 흰색 테두리 두께
        
        # 2x2 그리드 캔버스 크기 설정 (흰색 배경)
        grid_w = 2 * w + divider
        grid_h = 2 * h + divider
        grid_img = Image.new("RGB", (grid_w, grid_h), (255, 255, 255))
        
        # 4개 컷 붙이기
        grid_img.paste(img1, (0, 0))
        grid_img.paste(img2, (w + divider, 0))
        grid_img.paste(img3, (0, h + divider))
        grid_img.paste(img4, (w + divider, h + divider))
        
        # 그리드 이미지 저장
        grid_path = f"output/t_toon_{timestamp}_grid.png"
        grid_img.save(grid_path, "PNG")
        print(f"   └─ ✅ 2x2 그리드 툰 생성 완료: {grid_path}")
        
        # 워터마크 자동 삽입 연동
        try:
            from add_watermark import add_watermark_to_images
            add_watermark_to_images()
        except Exception as w_err:
            print(f"   └─ ⚠️ 워터마크 자동 삽입 실패: {str(w_err)}")
            
        return grid_path
    except Exception as e:
        print(f"   └─ ❌ 그리드 병합 에러 발생: {str(e)}")
        return None

def download_webtoon_images(json_output, timestamp):
    if not json_output:
        return
    
    cuts = json_output.get("cuts", [])
    if not cuts:
        print("⚠️ 이미지 생성 실패: JSON 파일 내에 cuts 데이터가 없습니다.")
        return
        
    print("\n" + "=" * 75)
    print("🎨 [Step 4/4] 4컷 만화 이미지 자동 생성 및 다운로드 중...")
    print("=" * 75)
    
    for cut in cuts:
        cut_num = cut.get("cut_number", "?")
        prompt = cut.get("image_prompt", "")
        if not prompt:
            print(f"⚠️ [컷 {cut_num}] 이미지 프롬프트가 비어있어 생성을 건너뜁니다.")
            continue
            
        print(f"🎬 [컷 {cut_num}] 이미지 생성 중...")
        
        # Pollinations.ai API URL 구성 (한글 및 특수기호 인코딩 처리)
        encoded_prompt = urllib.parse.quote(prompt)
        # 고유 시드를 포함해 생성의 중복 방지 및 화질 조절
        seed_val = int(time.time()) + int(cut_num)
        # Flux 고화질 모델 명시 및 불필요한 노이즈 방지를 위해 enhance=false 적용 (깔끔한 2D 툰 스타일 유지)
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed_val}&model=flux&enhance=false"
        
        image_path = f"output/t_toon_{timestamp}_cut_{cut_num}.png"
        
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            with urllib.request.urlopen(req, timeout=90) as response:
                with open(image_path, "wb") as out_file:
                    out_file.write(response.read())
            print(f"   └─ ✅ 저장 완료: {image_path}")
        except Exception as e:
            print(f"   └─ ❌ 생성 실패: {str(e)}")
            
    print("=" * 75)
    
    # 2x2 그리드 병합 및 워터마크 연동 실행
    compile_2x2_grid(timestamp)

from pydantic import BaseModel
from typing import List

# Load environment variables
load_dotenv()

# Define structural schemas using Pydantic (matching src/schemas.py)
class CutDetail(BaseModel):
    cut_number: int        # 1, 2, 3, 4
    scene_description: str # 이미지 생성을 위한 한국어 연출 묘사
    dialogue: str          # 만화에 들어갈 대사 (말풍선 텍스트)
    image_prompt: str      # 마스터 프롬프트 + 현재 컷 연출이 결합된 영문 프롬프트

class FourCutToonResponse(BaseModel):
    episode_title: str     # 에피소드 제목
    topic: str             # 선정된 소재 키워드
    cuts: List[CutDetail]  # 1~4컷 상세 데이터

def _load_character_sheet():
    try:
        # Load from src/character_sheet.json or character_sheet.json
        sheet_path = os.path.join(os.path.dirname(__file__), "src", "character_sheet.json")
        if not os.path.exists(sheet_path):
            sheet_path = os.path.join(os.path.dirname(__file__), "character_sheet.json")
        with open(sheet_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "name": "강티 (Kang-Ti)",
            "species": "Hippopotamus (하마)",
            "personality": {
                "mbti": "ISTP",
                "description": "극도의 효율과 논리를 추구하는 철저한 이성주의자. 타인의 서운함이나 감정적 호소에 공감하지 못하며, 해결책 제시, 데이터 나열, 수치화된 정량적 사실을 제시하는 것을 선호함. 말투가 건조하며 명사 종결형을 선호함."
            },
            "visual_anchor": {
                "style": "Adorable and extremely simple 2D chibi character illustration in the style of Kakao Friends and Sanrio, round soft features, clean smooth medium-thick black outlines, flat solid colors, no gradients, no complex shadows, minimal soft pink blush on cheeks, solid light pastel background, clean digital vector art, kawaii aesthetic, cute character design",
                "appearance": "An adorable chubby chibi hippopotamus (하마) with cute light blue-grey skin, wearing transparent square-rimmed glasses, and a grey hoodie. The hippopotamus has small cute rounded ears, a broad rounded snout, and always has a neutral expression with a straight line mouth 😐.",
                "clothing": "Grey hoodie"
            }
        }

def run_native_pipeline():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY가 없습니다! .env 파일에 GEMINI_API_KEY를 올바르게 기입해 주세요."
        )
    
    # 0. Load the character sheet dynamically
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    char_mbti = sheet.get("personality", {}).get("mbti", "ISTP")
    char_desc = sheet.get("personality", {}).get("description", "")
    visual = sheet.get("visual_anchor", {})
    
    visual_anchor = (
        f"1. 그림체 스타일: {visual.get('style', '')}\n"
        f"2. 캐릭터 외모 & 종(Species): {visual.get('appearance', '')}\n"
        f"3. 캐릭터 의상: {visual.get('clothing', '')}"
    )

    # Configure the Google Gemini Client
    genai.configure(api_key=api_key)
    
    print("\n[Step 1/3] 🤖 Trend & Material Finder Agent 가동 중...")
    # -------------------------------------------------------------
    # Agent 1: Trend & Material Finder System Definition
    # -------------------------------------------------------------
    trend_system = (
        "당신은 인스타그램, 온라인 커뮤니티, 밈(Meme) 트렌드를 꿰뚫고 있는 트렌드 분석가이자 콘텐츠 기획자입니다. "
        "사람들이 일상생활(직장, 연애, 가족, 친구 등)에서 어떤 감정적 결핍이나 서운함을 느끼고 깊이 공감하는지 분석하고, "
        f"그중 {char_mbti} 성향의 극단적인 T형 캐릭터인 '{char_name}'가 '차가운 데이터와 논리'로 팩트 폭격을 날려 유머를 자아낼 수 있는 최적의 일상 갈등 상황 주제 1개만을 발굴해 냅니다."
    )
    
    trend_model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=trend_system
    )
    
    trend_prompt = (
        f"일상 속에서 T(사고형)와 F(감정형)의 태도 차이로 인해 서운해질 수 있는 갈등 상황이나 "
        f"비효율적인 직장/사회생활 상황 중 가장 재밌고 대중적인 공감을 얻을 수 있는 소재 1개를 선정해서 한글로 자세하게 설명해 주세요."
    )
    
    trend_response = trend_model.generate_content(
        trend_prompt,
        generation_config=genai.GenerationConfig(temperature=0.7)
    )
    selected_topic = trend_response.text
    print(f"👉 발굴된 주제:\n{selected_topic}\n")
    
    print("[Step 2/3] 🤖 T-Character Scenario Writer Agent 가동 중...")
    # -------------------------------------------------------------
    # Agent 2: T-Character Scenario Writer System Definition
    # -------------------------------------------------------------
    writer_system = (
        f"주인공 '{char_name}'는 {char_desc}\n\n"
        f"당신은 전달받은 소재를 바탕으로 {char_name}가 활약하는 4컷만화 스크립트를 작성합니다.\n"
        f"- 1컷: 문제 및 상황 발생 (F유형의 고민 제기)\n"
        f"- 2컷: {char_name}의 머릿속 분석 (이성주의, 수치화, 원인 분석)\n"
        f"- 3컷: {char_name}의 직설적인 조언 대사 (극단적 T 성향, 데이터 기반 팩폭 해결책)\n"
        f"- 4컷: 싸해진 현장 분위기 또는 결말 (주변 사람의 침묵, {char_name}의 😐 표정)"
    )
    
    writer_model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=writer_system
    )
    
    writer_prompt = (
        f"다음 발굴된 주제를 기반으로 {char_name}의 {char_mbti} 페르소나가 극대화된 4컷만화 시나리오 스크립트를 한글로 작성해 주세요.\n\n"
        f"[선정 주제]\n{selected_topic}\n\n"
        f"각 컷별로 이미지로 그리기 위해 구체적인 '한국어 연출 묘사(scene_description)'와 {char_name}의 '한글 대사/독백(dialogue)'을 상세히 기술하세요."
    )
    
    writer_response = writer_model.generate_content(
        writer_prompt,
        generation_config=genai.GenerationConfig(temperature=0.7)
    )
    raw_script = writer_response.text
    print("👉 작성된 만화 스크립트 완성.\n")
    
    print("[Step 3/3] 🤖 QC & Image Prompt Engineer Agent 검수 및 구조화 중...")
    # -------------------------------------------------------------
    # Agent 3: QC & Image Prompt Engineer System Definition
    # -------------------------------------------------------------
    qc_system = (
        "당신은 엄격한 웹툰 편집장 겸 최정상급 AI 프롬프트 엔지니어입니다.\n"
        f"1. 캐릭터 검수(Critique): 스크립트 대사 중 주인공 '{char_name}'가 다정하게 공감하거나 감정적으로 조언하는 부분이 있다면 가차 없이 퇴짜를 놓고, 매우 차갑고 기계적인 논리 대사로 변경하세요.\n"
        f"2. 영문 프롬프트 생성: 각 컷의 한국어 연출을 기반으로 이미지 생성용 영어 프롬프트를 완성합니다. 모든 프롬프트에는 아래의 '비주얼 닻(Visual Anchor)'을 엄격히 이식해야 합니다:\n"
        f"{visual_anchor}\n\n"
        f"3. 말풍선 내 한글 대사 강제 지정 (CRITICAL): 이미지 생성 시 말풍선이나 텍스트가 영어로 렌더링되지 않고 오직 깔끔한 한글로만 그려지도록 제어해야 합니다. 영문 이미지 프롬프트 내에 반드시 다음과 같은 포맷으로 한글 대사 삽입을 명령하세요:\n"
        f"   `A speech bubble from [Character] says '[한글 대사]' written in clean, legible, beautiful Korean text/characters (absolutely no English letters or English text)`. "
        f"영어나 알파벳이 노이즈로 섞이지 않도록 프롬프트로 강력하게 통제하여 오직 깨끗한 한글 텍스트만 렌더링되도록 하세요."
    )
    
    qc_model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        system_instruction=qc_system
    )
    
    qc_prompt = (
        f"이전 단계에서 작성된 4컷 스크립트를 철저히 검수하여 '{char_name}'의 {char_mbti} 캐릭터 성향을 완벽하게 맞추고, "
        f"비주얼 닻 가이드라인을 엄격히 적용한 영문 이미지 프롬프트를 생성하세요.\n\n"
        f"[작성된 스크립]\n{raw_script}\n\n"
        "반드시 JSON 스키마 규격을 충족하는 최종 JSON 데이터로 출력하세요."
    )
    
    # Native structured outputs using Pydantic!
    qc_response = qc_model.generate_content(
        qc_prompt,
        generation_config=genai.GenerationConfig(
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=FourCutToonResponse
        )
    )
    
    # Parse output as dictionary
    result_dict = json.loads(qc_response.text)
    return result_dict

def main():
    # 캐릭터 시트 로드하여 시작 화면에 동적 표시
    char_name = "강티 (Kang-Ti)"
    char_desc = "ISTP, Hippopotamus (하마)"
    try:
        sheet = _load_character_sheet()
        char_name = sheet.get("name", char_name)
        species = sheet.get("species", "하마")
        mbti = sheet.get("personality", {}).get("mbti", "ISTP")
        char_desc = f"{mbti}, {species}"
    except Exception:
        pass

    print("=" * 75)
    print("🚀 STARTING T-TOON NATIVE PIPELINE (T-툰 로컬 네이티브 구동) 🚀")
    print("=" * 75)
    print("💻 Mode: Local Python (Direct Gemini API Call - Bypasses Docker)")
    print(f"🎨 Persona: {char_name} ({char_desc}, Square Glasses, Grey Hoodie, Neutral Expression)")
    print("=" * 75)
    
    try:
        result = run_native_pipeline()
        
        # Save output
        os.makedirs("output", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/t_toon_{timestamp}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
            
        # Generate and download webtoon images
        if result:
            download_webtoon_images(result, timestamp)
            
        print("\n" + "=" * 75)
        print("🎉 PIPELINE COMPLETED SUCCESSFULLY! 🎉")
        print(f"📁 Output Saved Locally: {filename}")
        print("=" * 75)
        
        print(f"\n✨ Title: {result.get('episode_title', 'N/A')}")
        print(f"📌 Topic: {result.get('topic', 'N/A')}\n")
        print("=" * 75)
        
        for cut in result.get("cuts", []):
            cut_num = cut.get("cut_number", "?")
            print(f"\n[컷 {cut_num}] --------------------------------------------------")
            print(f"🎬 연출: {cut.get('scene_description', 'N/A')}")
            print(f"💬 대사 (말풍선): \"{cut.get('dialogue', 'N/A')}\"")
            print(f"🖼️ 이미지 프롬프트 (Eng):\n    👉 \033[94m{cut.get('image_prompt', 'N/A')}\033[0m")
        print("\n" + "=" * 75)
        
    except Exception as e:
        print("\n❌ Error running the native T-Toon Pipeline:")
        print(str(e))

if __name__ == "__main__":
    main()
