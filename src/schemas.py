from pydantic import BaseModel
from typing import List

class CutDetail(BaseModel):
    cut_number: int        # 1, 2, 3, 4
    scene_description: str # 이미지 생성을 위한 한국어 연출 묘사
    dialogue: str          # 만화에 들어갈 대사 (말풍선 텍스트)
    image_prompt: str      # 마스터 프롬프트 + 현재 컷 연출이 결합된 영문 프롬프트

class FourCutToonResponse(BaseModel):
    episode_title: str     # 에피소드 제목
    topic: str             # 선정된 소재 키워드
    cuts: List[CutDetail]  # 1~4컷 상세 데이터
