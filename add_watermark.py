import os
import sys
import subprocess

# Windows 터미널 한글/이모지 인코딩 오류(cp949) 방지 설정
try:
    sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# 1. Pillow 라이브러리 설치 확인 및 자동 설치
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("📦 Pillow 라이브러리가 없습니다. 자동 설치를 진행합니다...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow"])
    from PIL import Image, ImageDraw, ImageFont


def add_watermark_to_images():
    print("=" * 80)
    print("🏷️ [강티툰] 웹툰 이미지 워터마크 (@kangti_toon) 삽입 작업 시작")
    print("=" * 80)

    output_dir = "output"
    # 워터마크를 삽입할 이미지 목록 (프로필은 원형 크롭용이므로 제외하고, 웹툰 격자 이미지들만 자동 검색)
    webtoon_images = [
        f for f in os.listdir(output_dir) 
        if f.endswith(".png") and "profile" not in f.lower()
    ]


    watermark_text = "@kangti_toon"

    for img_name in webtoon_images:
        img_path = os.path.join(output_dir, img_name)
        if not os.path.exists(img_path):
            print(f"⚠️ 파일을 찾을 수 없어 건너뜁니다: {img_path}")
            continue

        try:
            # 이미지 열기
            img = Image.open(img_path).convert("RGBA")
            width, height = img.size

            # 새로운 투명 레이어 생성 (텍스트 전용)
            txt_layer = Image.new("RGBA", img.size, (255, 255, 255, 0))
            draw = ImageDraw.Draw(txt_layer)

            # 시스템 폰트 탐색 (Arial 등 기본 고딕체 사용)
            font_size = int(width * 0.025)  # 이미지 너비의 2.5% 크기 (약 25px)
            
            # Windows 및 macOS 공용 폰트 경로 탐색
            font = None
            font_names = ["arial.ttf", "calibri.ttf", "malgun.ttf", "Helvetica", "Arial"]
            for f_name in font_names:
                try:
                    font = ImageFont.truetype(f_name, font_size)
                    break
                except IOError:
                    continue
            
            if font is None:
                font = ImageFont.load_default()

            # 텍스트 크기 계산 (Pillow 버전에 맞게 안전하게 처리)
            try:
                text_w, text_h = draw.textsize(watermark_text, font=font)
            except AttributeError:
                # 최신 Pillow 버전 대응
                bbox = draw.textbbox((0, 0), watermark_text, font=font)
                text_w = bbox[2] - bbox[0]
                text_h = bbox[3] - bbox[1]

            # 워터마크 위치 설정: 맨 하단 정중앙 (2x2 그리드 선 하단 빈 공간 또는 여백 부근)
            # 약간의 여백(padding) 적용
            padding_y = int(height * 0.02)  # 아래에서 2% 위
            position = ((width - text_w) // 2, height - text_h - padding_y)

            # 반투명한 검은색/어두운 회색으로 텍스트 그리기 (투명도 알파값 100/255로 은은하게 삽입)
            draw.text(position, watermark_text, fill=(80, 80, 80, 110), font=font)

            # 원본 이미지와 텍스트 레이어 병합
            combined = Image.alpha_composite(img, txt_layer).convert("RGB")
            
            # 덮어쓰기 저장
            combined.save(img_path, "PNG")
            print(f"✅ 워터마크 삽입 완료: {img_path} (위치: 하단 중앙)")

        except Exception as e:
            print(f"❌ {img_name} 워터마크 작업 실패: {str(e)}")

    print("=" * 80)
    print("🎉 모든 웹툰 이미지에 공식 브랜드 워터마크 (@kangti_toon) 삽입이 성공적으로 완료되었습니다!")
    print("=" * 80)

if __name__ == "__main__":
    add_watermark_to_images()
