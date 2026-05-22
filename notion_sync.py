import os
import sys
import json
import base64
import argparse
import urllib.request
import urllib.parse
from datetime import datetime
from dotenv import load_dotenv

# Windows 터미널 한글/이모지 인코딩 오류(cp949) 방지 설정
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# .env 파일 로드
load_dotenv()


# Notion API 기본 설정
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY")

def upload_image_to_imgbb(image_path):
    """
    이미지를 ImgBB 무료 이미지 호스팅에 업로드하고 직속 URL을 가져옵니다.
    """
    if not IMGBB_API_KEY:
        print("⚠️ IMGBB_API_KEY가 .env 파일에 설정되어 있지 않습니다.")
        print("   이미지 업로드를 생건너뛰고 텍스트 정보만 노션에 연동합니다.")
        print("   (팁: https://api.imgbb.com/ 에서 10초 만에 무료 API 키를 발급받을 수 있습니다!)")
        return None

    if not os.path.exists(image_path):
        print(f"❌ 업로드할 이미지 파일을 찾을 수 없습니다: {image_path}")
        return None

    print(f"📤 [ImgBB] 이미지 업로드 중: {os.path.basename(image_path)}...")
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

def generate_instagram_caption(json_data):
    """
    만화 스크립트 JSON 데이터를 기반으로 인스타그램 업로드용 최적화 캡션을 작성합니다.
    """
    title = json_data.get("episode_title", "강티툰 에피소드")
    topic = json_data.get("topic", "일상의 한 순간")
    
    caption = []
    caption.append(f"🦛 **[강티툰] {title}** 🦛\n")
    caption.append(f"오늘의 극단적 T 효율 처방전: '{topic}'")
    caption.append("\n" + "=" * 30 + "\n")
    
    cuts = json_data.get("cuts", [])
    for cut in cuts:
        cut_num = cut.get("cut_number", "?")
        dialogue = cut.get("dialogue", "").strip()
        scene = cut.get("scene_description", "").strip()
        
        caption.append(f"🎬 {cut_num}컷: {scene}")
        if dialogue:
            caption.append(f"💬 \"{dialogue}\"")
        caption.append("")
        
    caption.append("=" * 30)
    caption.append("\n🤖 극도의 효율과 뼈 때리는 논리를 지향하는 하마 강티! 😐")
    caption.append("출퇴근길 지하철에서 만나는 T형 인간의 일상 생존기.")
    caption.append("\n📌 팔로우하고 매일 강티의 팩트 폭격을 받아보세요! 👉 @kangti_toon\n")
    caption.append("#강티툰 #인스타툰 #일상툰 #웹툰 #하마강티 #ISTP #T형인간 #공감툰 #직장인툰 #대학교 #개그툰")
    
    return "\n".join(caption)

def sync_to_notion(title, caption, image_url=None, publish_date=None):
    """
    Notion 데이터베이스에 페이지를 생성하고 텍스트 및 이미지 데이터를 전송합니다.
    """
    if not NOTION_API_KEY or not NOTION_DATABASE_ID:
        print("\n❌ Notion 설정 오류:")
        print("   .env 파일에 NOTION_API_KEY와 NOTION_DATABASE_ID가 누락되었습니다.")
        print("   README_Notion.md 가이드를 참조하여 키를 설정해주세요.")
        return False

    print("\n⚡ [Notion API] 노션 데이터베이스로 업로드 데이터 연동 중...")
    
    if not publish_date:
        publish_date = datetime.now().strftime("%Y-%m-%d")

    headers = {
        "Authorization": f"Bearer {NOTION_API_KEY}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    # 기본 본문 내용 블록 구성 (헤더, 복사용 코드 블록, 이미지 임베드)
    children_blocks = [
        {
            "object": "block",
            "type": "heading_2",
            "heading_2": {
                "rich_text": [{"type": "text", "text": {"content": "📱 인스타그램 모바일 복사용 본문 (Commute Copy)"}}]
            }
        },
        {
            "object": "block",
            "type": "code",
            "code": {
                "caption": [],
                "rich_text": [{"type": "text", "text": {"content": caption}}],
                "language": "plain text"
            }
        }
    ]

    # 이미지 URL이 있으면 Notion 페이지 본문에 이미지 블록 삽입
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
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": "⚠️ 이미지는 로컬 폴더(Google Drive)에서 수동으로 드래그 앤 드롭하여 이곳에 첨부해주세요."}}]
            }
        })

    # Notion API 전송 데이터 (데이터베이스 스키마 맞춤형 시도)
    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            # 1. 제목 (Title) - 필수
            "Name": {
                "title": [
                    {"text": {"content": title}}
                ]
            },
            # 2. 상태 (Select)
            "상태": {
                "status": {
                    "name": "대기 중"
                }
            },
            # 3. 발행 예정일 (Date)
            "발행 예정일": {
                "date": {
                    "start": publish_date
                }
            },
            # 4. 인스타 본문 (Rich Text)
            "인스타 본문": {
                "rich_text": [
                    {"text": {"content": caption[:1500]}}  # 텍스트 크기 제한 안전 가드
                ]
            }
        },
        "children": children_blocks
    }

    # 1차 시도: 모든 프로퍼티 전송 (상태, 날짜, 인스타 본문이 정의되어 있다고 가정)
    url = "https://api.notion.com/v1/pages"
    req_data = json.dumps(payload).encode("utf-8")
    
    req = urllib.request.Request(
        url, 
        data=req_data,
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            res_data = json.loads(response.read().decode("utf-8"))
            page_url = res_data.get("url")
            print(f"🎉 성공적으로 노션 연동 완료! 생성된 페이지 URL:")
            print(f"👉 {page_url}")
            return True
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        error_json = json.loads(error_body)
        print(f"⚠️ 1차 연동 실패 (속성 불일치 가능성): {error_json.get('message', '')}")
        print("🔄 [안전 대비 모드] 데이터베이스의 기본 'Name' 속성만 사용해 2차 업로드를 시도합니다...")
        
        # 2차 시도: Notion 스키마 오류를 우회하기 위해, 필수 'Name'만 보내고 모든 상세 내용은 본문(Children)으로 삽입!
        fallback_properties = {
            "Name": {
                "title": [
                    {"text": {"content": title}}
                ]
            }
        }
        
        # 2차 시도용 본문 정보 추가 (메타 정보 추가 삽입)
        meta_blocks = [
            {
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [
                        {"type": "text", "text": {"content": f"📅 발행 예정일: {publish_date}  |  🚦 상태: 대기 중", "annotations": {"bold": True}}}
                    ]
                }
            }
        ]
        fallback_children = meta_blocks + children_blocks
        
        payload_fallback = {
            "parent": {"database_id": NOTION_DATABASE_ID},
            "properties": fallback_properties,
            "children": fallback_children
        }
        
        req_data_fallback = json.dumps(payload_fallback).encode("utf-8")
        req_fallback = urllib.request.Request(
            url, 
            data=req_data_fallback,
            headers=headers,
            method="POST"
        )
        
        try:
            with urllib.request.urlopen(req_fallback, timeout=30) as response:
                res_data = json.loads(response.read().decode("utf-8"))
                page_url = res_data.get("url")
                print(f"🎉 안전 대비 모드로 노션 연동에 성공했습니다! 생성된 페이지 URL:")
                print(f"👉 {page_url}")
                print("💡 (팁: 노션 데이터베이스의 열 이름에 '상태', '발행 예정일', '인스타 본문'이 정확히 존재하지 않아도, 페이지 본문 내에 완벽하게 내용이 생성되었습니다!)")
                return True
        except Exception as ex:
            print(f"❌ 안전 대비 모드 연동도 실패했습니다: {str(ex)}")
            return False
            
    except Exception as e:
        print(f"❌ 노션 API 연동 중 오류 발생: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(description="강티툰 결과물 Notion 및 ImgBB 클라우드 연동 스크립트")
    parser.add_argument("--image", type=str, help="노션에 연동할 로컬 이미지 파일 경로")
    parser.add_argument("--title", type=str, help="에피소드 제목")
    parser.add_argument("--caption", type=str, help="인스타그램 업로드용 본문 텍스트 (생략 시 자동 생성)")
    parser.add_argument("--json", type=str, help="파이프라인 결과 JSON 파일 경로 (전달 시 제목 및 본문 자동 구성)")
    parser.add_argument("--date", type=str, help="발행 예정일 (YYYY-MM-DD 포맷, 기본값은 오늘)")

    args = parser.parse_args()

    # 인자가 아무것도 없으면 대화형(Interactive) 가이드 작동
    if len(sys.argv) == 1:
        print("=" * 80)
        print("🦛 [강티툰 노션/클라우드 연동 모듈] 대화형 실행 가이드")
        print("=" * 80)
        
        # 1. 이미지 폴더 목록 가져와 선택하게 하기
        output_dir = "output"
        images = []
        if os.path.exists(output_dir):
            images = [f for f in os.listdir(output_dir) if f.endswith(".png") and "profile" not in f]
        
        if not images:
            print("⚠️ 'output' 폴더에 연동할 만화 이미지(.png) 파일이 없습니다.")
            print("   파이프라인을 먼저 돌려 만화를 생성해주세요.")
            return

        print("📸 연동 가능한 로컬 이미지 목록:")
        for idx, img in enumerate(images, 1):
            print(f"   [{idx}] {img}")
        
        try:
            choice = input(f"\n👉 연동할 이미지 번호를 선택하세요 (1-{len(images)}): ")
            selected_img = os.path.join(output_dir, images[int(choice) - 1])
        except Exception:
            print("❌ 잘못된 선택입니다. 프로그램을 종료합니다.")
            return

        # 2. 에피소드 제목 입력받기
        default_title = os.path.basename(selected_img).replace(".png", "")
        title = input(f"📝 에피소드 제목을 입력하세요 (기본값: {default_title}): ") or default_title
        
        # 3. 캡션 입력받기
        print("\n✏️ 인스타그램에 올릴 본문(캡션) 내용을 간단히 작성해주세요.")
        print("   (줄바꿈 가능, 입력을 마치려면 빈 줄에서 엔터를 치거나 대사를 입력하세요)")
        caption_lines = []
        while True:
            line = input()
            if line == "":
                break
            caption_lines.append(line)
        
        caption = "\n".join(caption_lines)
        if not caption:
            caption = f"🦛 오늘도 뼈 때리는 강티의 효율 생존기! 😐\n\n📌 인스타 계정 팔로우하고 매일 강티의 팩폭 조언을 확인하세요! 👉 @kangti_toon\n\n#강티툰 #인스타툰 #ISTP #하마강티"

        image_path = selected_img
        publish_date = None

    else:
        # 명령행 인자가 전달된 경우
        image_path = args.image
        title = args.title
        caption = args.caption
        publish_date = args.date
        
        # JSON 파일을 전달받아 연동하는 경우
        if args.json:
            try:
                with open(args.json, "r", encoding="utf-8") as f:
                    json_data = json.load(f)
                
                title = json_data.get("episode_title", title or "강티툰 새로운 에피소드")
                if not caption:
                    caption = generate_instagram_caption(json_data)
                
                # 이미지 경로가 명시되지 않은 경우, output 폴더 내 해당 시간대 파일 검색 매칭
                if not image_path:
                    # JSON 파일명 구조가 t_toon_YYYYMMDD_HHMMSS.json 일 때 매칭
                    base_name = os.path.basename(args.json).replace(".json", "")
                    # 4컷 통합된 한국어 grid 이미지 탐색 (가장 최근 수정 파일 등)
                    # 만약 grid_korean 등이 있으면 그걸 매칭
                    output_dir = "output"
                    candidates = [
                        os.path.join(output_dir, "kang_ti_4cut_grid_korean.png"),
                        os.path.join(output_dir, "kang_ti_episode_3.png"),
                        os.path.join(output_dir, "kang_ti_episode_2.png")
                    ]
                    for cand in candidates:
                        if os.path.exists(cand):
                            image_path = cand
                            break
            except Exception as e:
                print(f"❌ JSON 파싱 오류: {str(e)}")

    if not title:
        title = "강티툰 에피소드"
        
    # 4. 이미지 업로드 (선택 사항)
    image_url = None
    if image_path:
        image_url = upload_image_to_imgbb(image_path)
        
    # 5. Notion API 연동
    sync_to_notion(title, caption, image_url, publish_date)

if __name__ == "__main__":
    main()
