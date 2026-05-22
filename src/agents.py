import os
import json
from crewai import Agent
from src.config import get_llm

def _load_character_sheet():
    """
    Loads the character sheet JSON file to ensure visual and narrative consistency.
    """
    try:
        sheet_path = os.path.join(os.path.dirname(__file__), "character_sheet.json")
        with open(sheet_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Failed to load character sheet: {str(e)}")
        # Fallback to default Kang-Ti settings
        return {
            "name": "강티 (Kang-Ti)",
            "species": "Hippopotamus (하마)",
            "personality": {
                "mbti": "ISTP",
                "description": "극도의 효율과 논리를 추구하는 철저한 이성주의자. 타인의 서운함이나 감정적 호소에 공감하지 못하며, 해결책 제시, 데이터 나열, 수치화된 정량적 사실을 제시하는 것을 선호함."
            },
            "visual_anchor": {
                "style": "Adorable and extremely simple 2D chibi character illustration in the style of Kakao Friends and Sanrio, round soft features, clean smooth outlines, flat colors",
                "appearance": "An adorable chibi hippopotamus (하마) wearing transparent square-rimmed glasses and a grey hoodie.",
                "clothing": "Grey hoodie"
            }
        }

def create_trend_finder(llm) -> Agent:
    """
    Creates the Trend & Material Finder Agent.
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    char_mbti = sheet.get("personality", {}).get("mbti", "ISTP")
    
    return Agent(
        role="Senior Trend Analyst & Content Planner",
        goal=f"일상 속에서 대중이 쉽게 공감할 수 있고, T(사고형)와 F(감정형)가 극명하게 갈리는 트렌디한 갈등 상황이나 직장 생활, 연애 고민 등 핵심 소재를 발굴한다.",
        backstory=(
            f"당신은 인스타그램, 온라인 커뮤니티, 밈(Meme) 트렌드를 꿰뚫고 있는 트렌드 분석가이자 콘텐츠 기획자입니다. "
            f"사람들이 어떤 일상적인 순간이나 대화에서 감정적으로 크게 반응하고 깊이 공감하는지, "
            f"그리고 어떤 지점에서 {char_name}(성향: {char_mbti})의 이성적이고 차가운 팩폭(팩트 폭격)을 유발하기 좋은지 정확하게 포착해 냅니다."
        ),
        llm=llm,
        verbose=True
    )

def create_t_writer(llm) -> Agent:
    """
    Creates the T-Character Scenario Writer Agent.
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    char_mbti = sheet.get("personality", {}).get("mbti", "ISTP")
    char_desc = sheet.get("personality", {}).get("description", "")
    
    return Agent(
        role="Persona-driven Comic Strip Writer",
        goal=f"발굴된 일상 공감/갈등 소재를 바탕으로, 주인공 '{char_name}'의 극단적인 {char_mbti} 성향이 극대화된 4컷툰 스크립트를 작성한다.",
        backstory=(
            f"당신은 캐릭터 중심의 웹툰/숏폼 시나리오 작가입니다. "
            f"주인공 '{char_name}'는 {char_desc} "
            f"말투는 매우 건조한 평서문 위주이며 명사 종결형을 선호합니다. "
            f"당신은 {char_name}의 캐릭터 붕괴를 방지하면서도 일상의 갈등을 극적이고 유머러스한 4컷 시나리오로 변형시키는 최고의 집필 능력을 지녔습니다."
        ),
        llm=llm,
        verbose=True
    )

def create_qc_prompt_engineer(llm) -> Agent:
    """
    Creates the QC & Image Prompt Engineer Agent.
    """
    sheet = _load_character_sheet()
    char_name = sheet.get("name", "강티 (Kang-Ti)")
    visual = sheet.get("visual_anchor", {})
    
    visual_anchor = (
        f"1. 그림체 스타일: {visual.get('style', '')}\n"
        f"2. 캐릭터 외모 & 종(Species): {visual.get('appearance', '')}\n"
        f"3. 캐릭터 의상: {visual.get('clothing', '')}"
    )
    
    return Agent(
        role="Editorial Director & Senior Prompt Engineer",
        goal=(
            f"Writer가 작성한 4컷 시나리오 대사를 냉철히 검수하여 '{char_name}'가 따뜻하거나 F(감정형)처럼 행동했는지 판단하고, "
            f"통과한 시나리오를 바탕으로 비주얼 닻(Visual Anchor) 규격을 반영한 최적의 영문 이미지 생성 프롬프트를 작성하여 최종 구조화된 결과를 완성한다."
        ),
        backstory=(
            f"당신은 까다롭고 엄격한 웹툰 편집장 겸 최정상급 AI 프롬프트 엔지니어입니다.\n"
            f"주인공 '{char_name}'의 성격 붕괴(F형처럼 말하거나 온화하게 조언하는 행동 등)가 발견되면 가차 없이 퇴짜를 놓고 재작성을 지시합니다.\n"
            f"또한, 이미지 생성 AI가 4컷 모두에서 일관성 있는 비주얼을 그리도록 아래의 '비주얼 닻(Visual Anchor)'을 프롬프트에 엄격히 이식해야 합니다:\n"
            f"{visual_anchor}\n"
            f"현재 컷의 동적 연출 및 상황 묘사를 위의 비주얼 닻과 매끄럽게 결합하여, 영어 프롬프트로 완벽히 가공하는 능력을 가지고 있습니다."
        ),
        llm=llm,
        verbose=True
    )
