import os
import json
import urllib.parse
import urllib.request
import time

def test_hippo_character_generation():
    # 1. 캐릭터 시트 로드
    character_sheet_path = "src/character_sheet.json"
    if not os.path.exists(character_sheet_path):
        print(f"❌ 캐릭터 시트 파일을 찾을 수 없습니다: {character_sheet_path}")
        return
        
    with open(character_sheet_path, "r", encoding="utf-8") as f:
        sheet = json.load(f)
        
    name = sheet["name"]
    visual = sheet["visual_anchor"]
    
    print("=" * 75)
    print(f"🦛 캐릭터 시트 기반 이미지 테스트: {name}")
    print("=" * 75)
    
    # 2. 강티의 비주얼 닻 구성
    style = visual["style"]
    appearance = visual["appearance"]
    
    # 테스트 액션 추가 (데스크톱에서 코딩하고 있는 귀여운 하마 강티)
    action = "Sitting at a clean simple wooden desk typing on a laptop, coding, working diligently."
    
    # 최종 결합 프롬프트 구성
    prompt = f"{style}. {appearance} {action}"
    
    print(f"📝 Prompt: {prompt}\n")
    
    encoded_prompt = urllib.parse.quote(prompt)
    seed_val = 7711  # 고정 시드 사용
    
    # enhance=false 파라미터 적용 (2D 선명한 라인을 위해 절대적으로 필요)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed_val}&enhance=false"
    
    os.makedirs("output", exist_ok=True)
    image_path = "output/test_kang_ti_hippo.png"
    
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        start_time = time.time()
        print("🎨 Sending request to Pollinations.ai (Flux Model)...")
        with urllib.request.urlopen(req, timeout=90) as response:
            with open(image_path, "wb") as out_file:
                out_file.write(response.read())
        elapsed = time.time() - start_time
        print(f"✅ 저장 성공: {image_path} ({elapsed:.2f}s)")
        print(f"📁 절대 경로: {os.path.abspath(image_path)}")
        print("=" * 75)
    except Exception as e:
        print(f"❌ 생성 실패: {str(e)}")
        print("=" * 75)

if __name__ == "__main__":
    test_hippo_character_generation()
