from crewai import Crew, Process
from src.config import get_llm
from src.agents import create_trend_finder, create_t_writer, create_qc_prompt_engineer
from src.tasks import create_topic_selection_task, create_scriptwriting_task, create_critique_prompting_task

def run_t_toon_pipeline():
    """
    Assembles the T-Toon Automated Pipeline Crew and executes it.
    Returns the CrewOutput object which contains the structured JSON result.
    """
    # 1. Initialize Google Gemini LLM
    # gemini-2.5-flash is exceptionally fast, highly accurate, and supports structured JSON outputs perfectly.
    llm = get_llm(model_name="gemini-2.5-flash", temperature=0.7)
    
    # 2. Create agents
    trend_finder = create_trend_finder(llm)
    t_writer = create_t_writer(llm)
    qc_prompt_engineer = create_qc_prompt_engineer(llm)
    
    # 3. Create tasks
    task1 = create_topic_selection_task(trend_finder)
    task2 = create_scriptwriting_task(t_writer)
    task3 = create_critique_prompting_task(qc_prompt_engineer)
    
    # 4. Assemble the Crew
    crew = Crew(
        agents=[trend_finder, t_writer, qc_prompt_engineer],
        tasks=[task1, task2, task3],
        process=Process.sequential,
        verbose=True
    )
    
    # 5. Kickoff the execution
    result = crew.kickoff()
    return result
