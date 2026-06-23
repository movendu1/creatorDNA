import re
import json
import logging
from typing import List, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)

def analyze_psychology(posts: List[Any], handle: str) -> Dict[str, Any]:
    """
    Detects psychological triggers per post and outputs trigger frequency scores.
    Returns:
        {
            "triggers": { "FOMO": 0.12, "social_proof": 0.35, "curiosity": 0.45, ... }
        }
    """
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    openai_key = getattr(settings, "OPENAI_API_KEY", "")
    has_openai = openai_key and openai_key != "sk-proj-placeholder" and openai_key.strip()
    
    if not has_gemini and not has_openai:
        logger.info(f"No LLM keys configured. Running HEURISTIC Psychology Analyzer for {handle}.")
        return _run_heuristic_analysis(posts)

    try:
        return _run_llm_analysis(posts, handle)
    except Exception as e:
        logger.error(f"LLM psychology analysis failed: {e}. Falling back to heuristics.")
        return _run_heuristic_analysis(posts)


def _run_heuristic_analysis(posts: List[Any]) -> Dict[str, Any]:
    triggers = ["FOMO", "social_proof", "curiosity", "authority", "scarcity", "aspiration", "community"]
    counts = {t: 0 for t in triggers}

    for post in posts:
        content = (post.content_text or "").strip().lower()
        if not content:
            continue

        if any(w in content for w in ["now", "hurry", "miss out", "don't miss", "today only", "deadline"]):
            counts["FOMO"] += 1
        if any(w in content for w in ["followers", "students", "clients", "reviews", "testi", "people say", "joins"]):
            counts["social_proof"] += 1
        if any(w in content for w in ["secret", "reveal", "curious", "behind", "uncover", "hidden", "how to", "why"]):
            counts["curiosity"] += 1
        if any(w in content for w in ["years of", "lessons", "rules", "certified", "credentials", "formula", "science"]):
            counts["authority"] += 1
        if any(w in content for w in ["spots left", "limited", "only 5", "last chance", "exclusive"]):
            counts["scarcity"] += 1
        if any(w in content for w in ["dream", "future", "goals", "freedom", "earn", "scale", "become", "achieve"]):
            counts["aspiration"] += 1
        if any(w in content for w in ["together", "we", "community", "tribe", "group", "fellow", "join us"]):
            counts["community"] += 1

    total = sum(counts.values()) or 1
    trigger_scores = {t: round(counts[t] / total, 2) for t in triggers}
    
    # Ensure there is a baseline score map if counts were 0
    if sum(trigger_scores.values()) == 0:
        trigger_scores = {
            "authority": 0.35,
            "curiosity": 0.25,
            "social_proof": 0.15,
            "aspiration": 0.12,
            "community": 0.08,
            "FOMO": 0.03,
            "scarcity": 0.02
        }

    return {"triggers": trigger_scores}


def _run_llm_analysis(posts: List[Any], handle: str) -> Dict[str, Any]:
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    # Send top 20 posts snippets to LLM
    sorted_posts = sorted(posts, key=lambda p: (p.likes or 0), reverse=True)[:20]
    snippets = []
    for idx, p in enumerate(sorted_posts):
        text = (p.content_text or "").strip()
        if text:
            snippets.append(f"Post {idx}: \"{text[:400]}\"...")
            
    input_text = "\n\n".join(snippets)
    
    system_instruction = (
        "You are an expert copy psychology analyzer.\n"
        "Assess the frequency and dominance of the following psychological triggers in the creator's posts:\n"
        "- 'FOMO' (Fear of missing out, deadlines, urgency)\n"
        "- 'social_proof' (metrics, followers, student testimonies, client results)\n"
        "- 'curiosity' (open curiosity loops, secrets, 'why this happens' hooks)\n"
        "- 'authority' (frameworks, lessons, professional status, credential display)\n"
        "- 'scarcity' (limited availability, exclusive cohorts)\n"
        "- 'aspiration' (lifestyle design, financial freedom, long-term goals)\n"
        "- 'community' (inclusive vocabulary: we, group, tribe, collective advice)\n\n"
        "Return ONLY a valid JSON object matching this schema:\n"
        "{\n"
        "  \"triggers\": {\n"
        "    \"FOMO\": float, \"social_proof\": float, \"curiosity\": float, \"authority\": float, \"scarcity\": float, \"aspiration\": float, \"community\": float\n"
        "  }\n"
        "}\n"
        "Ensure the sum of all percentages is exactly 1.0. Do not include markdown markers or backticks."
    )
    user_prompt = f"Analyze the psychological triggers of creator @{handle} based on their post snippets:\n\n{input_text}"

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
