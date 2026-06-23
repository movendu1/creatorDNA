import re
import json
import logging
from typing import List, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)

def analyze_storytelling(posts: List[Any], handle: str) -> Dict[str, Any]:
    """
    Classifies posts into storytelling categories and aggregates the distribution.
    Returns:
        {
            "distribution": { "heros_journey": 0.15, "personal_story": 0.25, ... }
        }
    """
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    openai_key = getattr(settings, "OPENAI_API_KEY", "")
    has_openai = openai_key and openai_key != "sk-proj-placeholder" and openai_key.strip()
    
    if not has_gemini and not has_openai:
        logger.info(f"No LLM keys configured. Running HEURISTIC Storytelling Analyzer for {handle}.")
        return _run_heuristic_analysis(posts)

    try:
        return _run_llm_analysis(posts, handle)
    except Exception as e:
        logger.error(f"LLM storytelling analysis failed: {e}. Falling back to heuristics.")
        return _run_heuristic_analysis(posts)


def _run_heuristic_analysis(posts: List[Any]) -> Dict[str, Any]:
    structures = ["heros_journey", "personal_story", "failure_story", "lesson-format", "case_study", "framework-driven"]
    counts = {s: 0 for s in structures}

    for post in posts:
        content = (post.content_text or "").strip().lower()
        if not content:
            continue

        if any(w in content for w in ["valley", "struggle", "finally", "overcome", "suddenly", "mentor"]):
            counts["heros_journey"] += 1
        elif any(w in content for w in ["i failed", "mistake", "error", "lost", "regret", "worst", "screwed"]):
            counts["failure_story"] += 1
        elif any(w in content for w in ["case study", "client", "revenue", "saved", "increased", "numbers", "audit"]):
            counts["case_study"] += 1
        elif any(w in content for w in ["framework", "system", "blueprint", "steps", "guide", "tactic"]):
            counts["framework-driven"] += 1
        elif any(w in content for w in ["years ago", "my life", "i was", "i am", "family", "personal", "decided"]):
            counts["personal_story"] += 1
        else:
            counts["lesson-format"] += 1

    total = sum(counts.values()) or 1
    distribution = {s: round(counts[s] / total, 2) for s in structures}
    
    # Ensure there is a baseline distribution if counts were 0
    if sum(distribution.values()) == 0:
        distribution = {
            "lesson-format": 0.40,
            "personal_story": 0.20,
            "framework-driven": 0.15,
            "heros_journey": 0.10,
            "case_study": 0.10,
            "failure_story": 0.05
        }

    return {"distribution": distribution}


def _run_llm_analysis(posts: List[Any], handle: str) -> Dict[str, Any]:
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    # Send top 20 posts snippets to LLM
    sorted_posts = sorted(posts, key=lambda p: (p.likes or 0), reverse=True)[:20]
    snippets = []
    for idx, p in enumerate(sorted_posts):
        text = (p.content_text or "").strip()
        if text:
            snippets.append(f"Post {idx} (ID: {p.id}): \"{text[:400]}\"...")
            
    input_text = "\n\n".join(snippets)
    
    system_instruction = (
        "You are an expert storytelling structures analyzer.\n"
        "Classify the writing structure of each post snippet into one of these structures:\n"
        "- 'heros_journey': standard hero journey (valley, call, mentor, resolution)\n"
        "- 'personal_story': simple personal stories, updates, or life sharing\n"
        "- 'failure_story': focusing on a mistake, failure, or loss\n"
        "- 'lesson-format': educational lesson without a deep personal story\n"
        "- 'case_study': highlighting a client, business audit, or growth metric report\n"
        "- 'framework-driven': detailing a step-by-step framework or blueprint\n\n"
        "Aggregate the results and return ONLY a valid JSON object matching this schema:\n"
        "{\n"
        "  \"distribution\": {\n"
        "    \"heros_journey\": float, \"personal_story\": float, \"failure_story\": float, \"lesson-format\": float, \"case_study\": float, \"framework-driven\": float\n"
        "  }\n"
        "}\n"
        "Ensure the sum of all percentages is exactly 1.0. Do not include markdown markers or backticks."
    )
    user_prompt = f"Analyze the storytelling patterns of creator @{handle} based on their post snippets:\n\n{input_text}"

    if has_gemini:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=gemini_key)
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.1
            )
        )
        content = response.text.strip()
    else:
        from langchain_openai import ChatOpenAI
        from langchain_core.prompts import ChatPromptTemplate
        
        llm = ChatOpenAI(
            api_key=settings.OPENAI_API_KEY,
            model="gpt-4o-mini",
            temperature=0.1
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_instruction),
            ("user", user_prompt)
        ])
        
        chain = prompt | llm
        response = chain.invoke({})
        content = response.content.strip()
    
    content = re.sub(r"^```json\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    
    return json.loads(content)
