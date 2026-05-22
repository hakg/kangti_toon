import os
import urllib.parse
import urllib.request
import time

def generate_hippo_4cut_grid():
    print("=" * 80)
    print("🦛 [하마 강티] 4컷 그리드 통합 웹툰 생성기 (일관성 극대화 버전)")
    print("=" * 80)
    
    # 1. 공통 스타일 및 캐릭터 정의 (극도로 구체화하여 3D 셰이딩 및 헤어스타일 변형 억제)
    style = (
        "A single page of 4-panel comic strip, perfectly divided into a 2x2 grid layout by thick clean white borders. "
        "Extremely simple and cute 2D chibi cartoon illustration, in the style of Kakao Friends and Sanrio. "
        "Clean smooth medium-thick black outlines, flat solid colors, absolutely no gradients, "
        "absolutely no 3D shading, no complex highlights, minimal soft pink blush on cheeks. "
        "Solid very light warm beige background, clean digital vector lineart, kawaii aesthetic."
    )
    
    character = (
        "The main character in all four panels is 'Kang-Ti', an adorable chubby chibi hippopotamus (하마) "
        "with smooth light blue-grey skin. He has a perfectly bald head with absolutely no hair, "
        "small rounded ears, and wears thick square-rimmed black glasses and a simple grey hoodie. "
        "He always has a completely neutral, expressionless straight-line mouth 😐."
    )
    
    # 2. 4개의 칸(패널) 상세 묘사
    panels = (
        "Panel 1 (top-left): Kang-Ti sits at an office desk next to a cute tiny yellow hamster friend who is shivering under a blanket. "
        "Panel 2 (top-right): Close-up of Kang-Ti adjusting his square black glasses with one finger, thinking logically. "
        "Panel 3 (bottom-left): Kang-Ti bluntly hands a small box of medicine and a water bottle to the hamster. "
        "Panel 4 (bottom-right): Kang-Ti is typing on his laptop with a neutral face, while the hamster friend next to him looks dumbfounded with a giant sweatdrop."
    )
    
    # 최종 프롬프트 조합
    final_prompt = f"{style} {character} {panels}"
    encoded_prompt = urllib.parse.quote(final_prompt)
    
    # 일관성 최적화용 고정 시드 사용
    seed_val = 5566
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed_val}&enhance=false"
    
    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)
    image_path = os.path.join(output_dir, "kang_ti_4cut_grid.png")
    
    print("\n🚀 [Flux Engine] 2x2 그리드 4컷 웹툰 통합 생성을 시작합니다...")
    print(f"📝 Prompt: {final_prompt[:150]}...")
    
    try:
        req = urllib.request.Request(
            url, 
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        start_time = time.time()
        with urllib.request.urlopen(req, timeout=120) as response:
            with open(image_path, "wb") as out_file:
                out_file.write(response.read())
        elapsed = time.time() - start_time
        print(f"   └─ ✅ 저장 완료: {image_path} ({elapsed:.2f}초)")
    except Exception as e:
        print(f"   └─ ❌ 생성 실패: {str(e)}")
        
    print("=" * 80)

if __name__ == "__main__":
    generate_hippo_4cut_grid()
