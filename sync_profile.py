import os
import sys
import json
import base64
import urllib.request
import urllib.parse
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

NOTION_API_KEY = os.getenv("NOTION_API_KEY")
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY")
TARGET_PAGE_ID = "368d43e0f2e880ddbd80fc5c0adf1511"  # 사용자 제공 페이지 ID

# Windows 터미널 cp949 인코딩 에러 방지
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

def upload_profile_image(image_path):
    """
    프로필 이미지를 ImgBB에 업로드하고 직속 URL을 가져옵니다.
    """
    if not IMGBB_API_KEY:
        print("⚠️ IMGBB_API_KEY가 .env 파일에 설정되어 있지 않습니다.")
        return None

    if not os.path.exists(image_path):
        print(f"❌ 프로필 이미지 파일을 찾을 수 없습니다: {image_path}")
        return None

    print(f"📤 [ImgBB] 프로필 이미지 업로드 중: {os.path.basename(image_path)}...")
    try:
        with open(image_path, "rb") as img_file:
            img_data = base64.b64encode(img_file.read()).decode("utf-8")
        
        url = "https://api.imgbb.com/1/upload"
        data = urllib.parse.urlencode({
            "key": IMGBB_API_KEY,
            "image": img_data
        }).encode("utf-8")
        
        req = urllib.request.Request(
            url, 
            data=data,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        
        with urllib.request.urlopen(req, timeout=30) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            if res_data.get("success"):
                image_url = res_data["data"]["url"]
                print(f"   └─ ✅ 업로드 완료! 이미지 URL: {image_url}")
                return image_url
            else:
                print(f"   └─ ❌ 업로드 실패: {res_data.get('error', {}).get('message', '알 수 없는 오류')}")
    except Exception as e:
        print(f"   └─ ❌ 업로드 실패 (네트워크/API 오류): {str(e)}")
    
    return None

def append_to_notion_page(page_id, image_url=None):
    """
    Notion 페이지 본문에 프로필 이미지와 공식 소개글 템플릿을 연동합니다.
    """
    if not NOTION_API_KEY:
        print("❌ NOTION_API_KEY가 .env 파일에 없습니다.")
        return False

    print(f"\n⚡ [Notion API] 노션 페이지({page_id}) 본문 업데이트 중...")
    
    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    # 프로필 글귀 정의
    bio_content = (
        "😐 극단적 효율주의 하마 '강티'의 일상 생존기\n"
        "📊 MBTI: ISTP (뼈 때리는 팩폭 처방전 제공)\n"
        "☕ \"공감보단 해결책, 서운함보단 인과관계.\"\n"
        "📩 비즈니스 문의: DM 또는 이메일\n"
        "👇 매일 낮 12시, 강티의 팩폭 배달!\n\n"
        "#강티툰 #인스타툰 #일상툰 #웹툰 #하마강티 #ISTP #T형인간 #공감툰 #직장인툰 #개그툰"
    )

    # Notion 블록 생성 데이터 정의
    children_blocks = [
        {
            "object": "block",
            "type": "heading_1",
            "heading_1": {
                "rich_text": [{"type": "text", "text": {"content": "📸 강티 공식 인스타그램 프로필 & 바이오 설정"}}]
            }
        },
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": "인스타그램 공식 계정 활성화를 위해 프로필 이미지와 소개글을 준비했습니다. 모바일에서 다운로드 및 복사해서 사용하세요."}}]
            }
        }
    ]

    # 이미지가 업로드된 경우 이미지 블록 추가
    if image_url:
        children_blocks.append({
            "object": "block",
            "type": "image",
            "image": {
                "type": "external",
                "external": {
                    "url": image_url
                }
            }
        })
    else:
        children_blocks.append({
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": "⚠️ 로컬 프로필 이미지 (output/kang_ti_profile.png)를 이 블록 아래에 드래그 앤 드롭으로 수동 삽입할 수도 있습니다."}}],
                "icon": {"emoji": "📸"}
            }
        })

    # 프로필 이름 및 본문 스크립트 블록 추가
    children_blocks.extend([
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "🏷️ 인스타그램 프로필 이름 (Profile Name)"}}]
            }
        },
        {
            "object": "block",
            "type": "callout",
            "callout": {
                "rich_text": [{"type": "text", "text": {"content": "하마 강티 | ISTP 일상툰 (@kangti_toon)"}, "annotations": {"bold": True}}],
                "icon": {"emoji": "🏷️"}
            }
        },

        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📝 인스타그램 공식 소개글 (Bio) - 모바일 복사용"}}]
            }
        },
        {
            "object": "block",
            "type": "code",
            "code": {
                "caption": [],
                "rich_text": [{"type": "text", "text": {"content": bio_content}}],
                "language": "plain text"
            }
        },
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📈 브랜드 스토리 및 캐릭터 아이덴티티 가이드"}}]
            }
        },
        {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": "페르소나: 논리적이고 차가운 말을 기계처럼 내뱉지만, 특유의 😐 무표정과 뚱뚱한 몸매 때문에 반전 귀여움을 주는 ISTP 하마."}}]
            }
        },
        {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": "핵심 키워드: 극도의 효율, 인과관계 우선, 건조한 어투, 뼈 때리는 논리, 감정 공감 실패 유머."}}]
            }
        },
        {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [{"type": "text", "text": {"content": "비주얼 가이드: 둥글둥글한 하늘회색 스킨, 검은색 사각 뿔테안경, 회색 후드티, bald head (머리칼 없음)."}}]
            }
        }
    ])

    url = f"https://api.notion.com/v1/blocks/{page_id}/children"
    payload = {"children": children_blocks}
    req_data = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(
        url, 
        data=req_data,
        headers=headers,
        method="PATCH"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            print("🎉 성공적으로 노션 페이지에 강티 프로필 정보 연동을 완료했습니다!")
            print(f"👉 페이지 링크: https://www.notion.so/{page_id.replace('-', '')}")
            return True
    except Exception as e:
        print(f"❌ 노션 페이지 업데이트 실패: {str(e)}")
        if hasattr(e, "read"):
            print(f"   └─ 상세 요인: {e.read().decode('utf-8')}")
        return False

def main():
    profile_path = "output/kang_ti_profile.png"
    
    # 1. 프로필 이미지 호스팅 업로드
    image_url = upload_profile_image(profile_path)
    
    # 2. 노션 페이지에 프로필 데이터 추가
    append_to_notion_page(TARGET_PAGE_ID, image_url)

if __name__ == "__main__":
    main()
