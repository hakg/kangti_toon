import os
import json
from crewai import Task
from src.schemas import FourCutToonResponse

def _load_character_sheet():
    """
    Loads the character sheet JSON file to ensure task description consistency.
    """
    try:
        sheet_path = os.path.join(os.path.dirname(__file__), "character_sheet.json")
        with open(sheet_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "name": "강티 (Kang-Ti)",
            "species": "Hippopotamus (하마)",
            "personality": {
                "mbti": "ISTP",
                "description": "극도의 효율과 논리를 추구하는 철저한 이성주의자."
            },
            "visual_anchor": {
                "style": "Adorable and extremely simple 2D chibi character illustration in the style of Kakao Friends and Sanrio",
                "appearance": "An adorable chibi hippopotamus (하마) wearing transparent square-rimmed glasses and a grey hoodie.",
                "clothing": "Grey hoodie"
            }
        }

def create_topic_selection_task(agent) -> Task:
    """
    Creates Task 1: Topic Generation
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    char_mbti = sheet.get("personality", {}).get("mbti", "ISTP")
    
    return Task(
        description=(
            f"일상 속에서 T(사고형)와 F(감정형)가 감정적/논리적으로 대립하거나 충돌하기 가장 흥미로운 갈등 상황을 브레인스토밍하고, "
            f"그중 직장 생활의 비효율성, 커플 사이의 사소한 서운함, 연애 고민, 또는 친구 간 위로가 필요한 상황 중 가장 공감대를 형성할 수 있는 최적의 주제 '1개'를 최종 선정하세요."
        ),
        expected_output="선정된 일상 속 대립 주제 및 해당 상황에 대한 구체적인 시놉시스 설명 (한글)",
        agent=agent
    )

def create_scriptwriting_task(agent) -> Task:
    """
    Creates Task 2: 4-Cut Scriptwriting
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    char_mbti = sheet.get("personality", {}).get("mbti", "ISTP")
    
    return Task(
        description=(
            f"이전 단계에서 선정된 주제를 바탕으로 주인공 '{char_name}'가 활약하는 4컷만화 스크립트를 작성하세요.\n"
            f"스크립트는 다음의 구성을 정확하게 지켜야 합니다:\n"
            f"- 1컷: 문제 및 상황 발생 (F유형의 고민 제기 또는 비효율적인 상황 목격)\n"
            f"- 2컷: '{char_name}'의 내면 분석 (감정을 배제하고 원인-결과, 수치, 혹은 타임라인 중심의 분석 착수)\n"
            f"- 3컷: '{char_name}'의 대사/해결책 제시 (초이성적이고 차가운 팩트 폭격, 위로라곤 눈꼽만큼도 없는 데이터 기반 해결책 제시)\n"
            f"- 4컷: 싸해진 현장 분위기 또는 결말 (주변 사람의 침묵, '{char_name}'의 😐 표정, 상황 종료)\n\n"
            f"각 컷별로 이미지로 그리기 위해 구체적인 '한국어 연출 묘사(scene_description)'와 만화에 들어갈 '{char_name}'의 '한글 대사/독백(dialogue)'을 상세히 기술하세요."
        ),
        expected_output="1컷부터 4컷까지 각각의 한국어 연출 묘사와 대사가 포함된 4컷만화 한글 시나리오 스크립트",
        agent=agent
    )

def create_critique_prompting_task(agent) -> Task:
    """
    Creates Task 3: Critique & Prompt Engineering
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    visual = sheet.get("visual_anchor", {})
    
    visual_anchor_guidelines = (
        f"1. 그림체 일관성: {visual.get('style', '')}\n"
        f"2. {char_name} 외모 & 종(Species): {visual.get('appearance', '')}\n"
        f"3. {char_name} 의상: {visual.get('clothing', '')}"
    )

    example_prompt = (
        f"'{visual.get('style', '')}. {visual.get('appearance', '')} "
        f"Sitting in front of a laptop at an office desk, looking serious, light solid pastel background.'"
    )

    return Task(
        description=(
            f"이전 단계에서 작성된 4컷 웹툰 스크립트를 엄격하게 검수(Critique)하고, 최종 JSON 형식으로 변환하세요.\n\n"
            f"1. 캐릭터 검수(Critique):\n"
            f"   - {char_name}의 대사나 행동이 너무 다정하거나, 따뜻한 감정적 위로를 건네는지(F처럼 말하는지) 매의 눈으로 심사하세요.\n"
            f"   - 만약 캐릭터 붕괴(따뜻함/감정 공감)가 발견된다면, 캐릭터의 정체성에 맞춰 훨씬 건조하고 초이성적인 해결책 및 명사 종결형 말투로 시나리오를 교정하세요.\n\n"
            f"2. 영문 이미지 프롬프트(image_prompt) 생성:\n"
            f"   - 각 컷의 연출 묘사(scene_description)를 기반으로 이미지 생성용 영어 프롬프트를 만드세요.\n"
            f"   - 모든 프롬프트에 {char_name}의 '비주얼 닻(Visual Anchor)'을 완벽하게 녹여내어, 4컷 내내 동일한 {char_name}가 유지되도록 하세요.\n"
            f"   - 비주얼 닻 가이드라인:\n"
            f"{visual_anchor_guidelines}\n"
            f"   - 예시: {example_prompt}\n"
            f"   - **말풍선 내 한글 대사 강제 지정 (CRITICAL)**: 이미지 생성 시 말풍선이나 텍스트가 영어로 렌더링되지 않고 **오직 깔끔한 한글**로만 그려지도록 제어해야 합니다. 영문 이미지 프롬프트 내에 반드시 다음과 같은 포맷으로 한글 대사 삽입을 명령하세요:\n"
            f"     `A speech bubble from [Character] says '[한글 대사]' written in clean, legible, beautiful Korean text/characters (absolutely no English letters or English text)`. "
            f"영어나 알파벳이 노이즈로 섞이지 않도록 프롬프트로 강력하게 통제해야 오직 깨끗한 한글 텍스트만 그려집니다.\n\n"
            f"3. 최종 데이터 구조 매핑:\n"
            f"   - 검수가 완료되고 프롬프트가 완성되면, 이를 FourCutToonResponse 스키마에 맞춘 JSON 구조로 완성해 제출해야 합니다."
        ),
        expected_output="FourCutToonResponse 스키마 규격을 충족하는 최종 웹툰 스크립트 및 영문 이미지 프롬프트 데이터셋 JSON",
        agent=agent,
        output_json=FourCutToonResponse
    )
