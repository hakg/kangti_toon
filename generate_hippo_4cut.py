import os
import urllib.parse
import urllib.request
import time

def generate_hippo_4cut_webtoon():
    print("=" * 80)
    print("🦛 [하마 강티]의 일상 공감 4컷툰 생성기 (Direct API 구동)")
    print("=" * 80)
    
    # 공통 마스터 스타일 및 캐릭터 닻 (캐릭터 시트 기반 - 일관성 극대화)
    style = (
        "Extremely simple and cute 2D chibi character illustration in the style of Kakao Friends and Sanrio, "
        "round soft features, clean smooth medium-thick black outlines, flat solid colors, absolutely no gradients, "
        "absolutely no 3D shading, no complex highlights, minimal soft pink blush on cheeks, "
        "solid light warm beige background, clean digital vector lineart, kawaii aesthetic, cute character design"
    )
    
    kang_ti = (
        "Kang-Ti is an adorable chubby chibi hippopotamus (하마) with cute light blue-grey skin. "
        "He has a perfectly bald head with absolutely no hair, and small cute rounded ears. "
        "He is wearing thick square-rimmed black glasses (never round glasses) and a simple grey hoodie. "
        "The hippopotamus always has a completely neutral, expressionless straight-line mouth 😐, showing no emotion."
    )
    
    # 4컷 시나리오 및 프롬프트 정의
    cuts = [
        {
            "cut_number": 1,
            "title": "1컷: 상황 발생 (F친구의 감기 하소연)",
            "korean_scene": "감기 기운이 있어 몸이 으슬으슬 춥다고 분홍 담요를 두르고 떨고 있는 아주 작고 귀여운 노란색 햄스터 친구와, 그 옆에서 무표정하게 물끄러미 바라보는 하마 강티.",
            "dialogue": "햄스터 친구: '하아... 나 감기 걸린 것 같아... 몸이 너무 으슬으슬해... (위로를 기대함)'",
            "action_prompt": "Kang-Ti is sitting at an office desk next to an adorable tiny chubby yellow hamster friend who is shivering under a pink blanket."
        },
        {
            "cut_number": 2,
            "title": "2컷: 강티의 팩트 분석 (이성주의 레이더 가동)",
            "korean_scene": "강티가 검지손가락으로 사각 안경을 슬쩍 올리며, 머리 위로 온도계, 24-72시간 등의 이성적인 분석 차트 기호가 둥둥 떠다니는 모습.",
            "dialogue": "강티 (속마음): '(주관적 엄살 제외, 잠복기 및 감염 경로 계산 시작)'",
            "action_prompt": "Kang-Ti is pushing up his thick square-rimmed black glasses with one finger. A simple logical light bulb and simple math chart symbols are floating above his head in a speech bubble."
        },
        {
            "cut_number": 3,
            "title": "3컷: 강티의 팩트 폭격 (데이터 기반 해결책)",
            "korean_scene": "강티가 세상 무표정한 얼굴로 햄스터 친구에게 종합 감기약 상자와 생수병을 불쑥 건네며 조언하는 모습.",
            "dialogue": "강티: '이거 먹어. 감기 바이러스 잠복기는 24~72시간이니까, 사흘 전 지옥철에서 감염됐을 확률이 94.2%야. 8시간 자.'",
            "action_prompt": "Kang-Ti is bluntly handing a tiny box of medicine and a plastic water bottle to the tiny yellow hamster friend with a completely expressionless face."
        },
        {
            "cut_number": 4,
            "title": "4컷: 싸해진 결말 (😐)",
            "korean_scene": "강티는 이미 자기 일에 집중해 노트북을 타이핑하고 있고, 옆에서 햄스터 친구는 식은땀을 흘리며 황당해하는 모습.",
            "dialogue": "햄스터 친구: '... (아니, 괜찮냐고 먼저 물어봐 줘야지...)'\n강티: '타닥타닥...😐'",
            "action_prompt": "Kang-Ti is typing on a grey laptop with a completely neutral face 😐, while the tiny yellow hamster friend next to him looks dumbfounded with a giant blue sweatdrop on his head."
        }
    ]
    
    os.makedirs("output", exist_ok=True)
    
    print("\n🚀 [Flux Engine] 4컷 만화 순차적 렌더링을 시작합니다 (개선된 일관성 프롬프트 적용)...\n")
    
    for cut in cuts:
        num = cut["cut_number"]
        print(f"🎬 [{cut['title']}]")
        print(f"💬 대사: {cut['dialogue']}")
        print(f"🖼️ 연출: {cut['korean_scene']}")
        
        # 3레이어 최종 프롬프트 결합
        final_prompt = f"{style}. {kang_ti}. {cut['action_prompt']}"
        encoded_prompt = urllib.parse.quote(final_prompt)
        
        # 일관성을 극대화하기 위해 모든 컷에 완전히 동일한 고정 시드 사용!
        seed_val = 4222
        url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1024&height=1024&nologo=true&seed={seed_val}&enhance=false"
        
        image_path = f"output/kang_ti_4cut_{num}.png"
        
        try:
            req = urllib.request.Request(
                url, 
                headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
            )
            start_time = time.time()
            with urllib.request.urlopen(req, timeout=90) as response:
                with open(image_path, "wb") as out_file:
                    out_file.write(response.read())
            elapsed = time.time() - start_time
            print(f"   └─ ✅ 저장 완료: {image_path} ({elapsed:.2f}초)")
        except Exception as e:
            print(f"   └─ ❌ 생성 실패: {str(e)}")
        print("-" * 80)
        
    print("\n🎉 [생성 완료] 하마 강티의 4컷 만화가 개선된 일관성 스타일로 저장되었습니다!")
    print("=" * 80)

if __name__ == "__main__":
    generate_hippo_4cut_webtoon()
