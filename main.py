import os
import json
import urllib.parse
import urllib.request
import time
from datetime import datetime
from src.crew import run_t_toon_pipeline

def compile_2x2_grid(timestamp):
    print("\n" + "=" * 70)
    print("🧩 [Step 5/5] 4컷 만화 이미지 2x2 그리드 콜라주 자동 생성 중...")
    print("=" * 70)
    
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
        
    print("\n" + "=" * 70)
    print("🎨 [Step 4/4] 4컷 만화 이미지 자동 생성 및 다운로드 중...")
    print("=" * 70)
    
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
            
    print("=" * 70)
    
    # 2x2 그리드 병합 및 워터마크 연동 실행
    compile_2x2_grid(timestamp)

def main():
    # 캐릭터 시트 로드하여 시작 화면에 동적 표시
    char_name = "강티 (Kang-Ti)"
    char_desc = "ISTP, Hippopotamus (하마)"
    try:
        sheet_path = os.path.join(os.path.dirname(__file__), "src", "character_sheet.json")
        if not os.path.exists(sheet_path):
            sheet_path = os.path.join(os.path.dirname(__file__), "character_sheet.json")
        with open(sheet_path, "r", encoding="utf-8") as f:
            sheet = json.load(f)
            char_name = sheet.get("name", char_name)
            species = sheet.get("species", "하마")
            mbti = sheet.get("personality", {}).get("mbti", "ISTP")
            char_desc = f"{mbti}, {species}"
    except Exception:
        pass

    print("=" * 70)
    print("🚀 STARTING T-TOON AUTOMATED PIPELINE (T-툰 자동화 파이프라인) 🚀")
    print("=" * 70)
    print("🤖 Model: Google Gemini (Optimized for Antigravity)")
    print("👥 Agents: Trend Finder, Scenario Writer, QC Prompt Engineer")
    print(f"🎨 Persona: {char_name} ({char_desc}, Square Glasses, Grey Hoodie, Neutral Expression)")
    print("=" * 70 + "\n")
    
    try:
        # 1. Run the CrewAI Pipeline
        result = run_t_toon_pipeline()
        
        # 2. Extract structured JSON output
        raw_output = getattr(result, "raw", str(result))
        json_output = None
        
        if hasattr(result, "json_dict") and result.json_dict:
            json_output = result.json_dict
        elif hasattr(result, "pydantic") and result.pydantic:
            # Pydantic v2 support
            if hasattr(result.pydantic, "model_dump"):
                json_output = result.pydantic.model_dump()
            else:
                json_output = result.pydantic.dict()
        else:
            # Fallback: try manual parsing of the raw output string
            try:
                cleaned = raw_output.strip()
                if cleaned.startswith("```json"):
                    cleaned = cleaned[7:]
                if cleaned.endswith("```"):
                    cleaned = cleaned[:-3]
                json_output = json.loads(cleaned.strip())
            except Exception:
                pass
        
        # 3. Save the results
        os.makedirs("output", exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/t_toon_{timestamp}.json"
        
        with open(filename, "w", encoding="utf-8") as f:
            if json_output:
                json.dump(json_output, f, ensure_ascii=False, indent=2)
            else:
                f.write(raw_output)
                
        # 4. Generate and download webtoon images if JSON parsing succeeded
        if json_output:
            download_webtoon_images(json_output, timestamp)
                
        # 4. Display a beautiful, premium visual summary
        print("\n" + "=" * 70)
        print("🎉 PIPELINE COMPLETED SUCCESSFULLY! 🎉")
        print(f"📁 Output Saved Locally: {filename}")
        print("=" * 70)
        
        if json_output:
            print(f"\n✨ Title: {json_output.get('episode_title', 'N/A')}")
            print(f"📌 Topic: {json_output.get('topic', 'N/A')}\n")
            print("=" * 70)
            
            for cut in json_output.get("cuts", []):
                cut_num = cut.get("cut_number", "?")
                print(f"\n[컷 {cut_num}] --------------------------------------------------")
                print(f"🎬 연출: {cut.get('scene_description', 'N/A')}")
                print(f"💬 대사 (말풍선): \"{cut.get('dialogue', 'N/A')}\"")
                print(f"🖼️ 이미지 프롬프트 (Eng):\n    👉 \033[94m{cut.get('image_prompt', 'N/A')}\033[0m")
            print("\n" + "=" * 70)
        else:
            print("\n⚠️ Raw Output (Failed to parse structured JSON):")
            print(raw_output)
            print("=" * 70)
            
    except Exception as e:
        print("\n❌ Error running the T-Toon Pipeline:")
        print(str(e))
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
