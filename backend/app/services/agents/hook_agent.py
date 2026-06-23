import re
import json
import logging
from typing import List, Dict, Any
from app.config import settings

logger = logging.getLogger(__name__)

def analyze_hooks(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    """
    Analyzes hook styles, opening patterns, and pulls verbatim top hook lines.
    Returns:
        {
            "distribution": { "contrarian": 0.42, "story": 0.21, ... },
            "extracted_hooks": [
                { "text": "...", "type": "contrarian", "likes": 120, "post_id": "..." }, ...
            ]
        }
    """
    # 1. Fallback heuristic/mock analysis if API keys are missing
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    openai_key = getattr(settings, "OPENAI_API_KEY", "")
    has_openai = openai_key and openai_key != "sk-proj-placeholder" and openai_key.strip()
    
    if not has_gemini and not has_openai:
        logger.info(f"No LLM keys configured. Running HEURISTIC Hook Analyzer for {handle}.")
        return _run_heuristic_analysis(posts, platform, handle)

    try:
        # LLM analysis logic here
        return _run_llm_analysis(posts, platform, handle)
    except Exception as e:
        logger.error(f"LLM hook analysis failed: {e}. Falling back to heuristics.")
        return _run_heuristic_analysis(posts, platform, handle)


def _run_heuristic_analysis(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    # Standard hook categories
    hook_types = ["contrarian", "story", "data", "authority", "curiosity-loop", "prediction", "other"]
    counts = {t: 0 for t in hook_types}
    
    extracted_hooks = []
    
    # Sort posts by engagement to extract the strongest hooks first
    sorted_posts = sorted(posts, key=lambda p: (p.likes or 0) + (p.comments or 0) * 2, reverse=True)
    
    for idx, post in enumerate(sorted_posts):
        content = (post.content_text or "").strip()
        if not content:
            continue
            
        # Get first line / sentence
        first_line = content.split('\n')[0].strip()
        # Clean markdown symbols
        first_line = re.sub(r'[*_#`\-\[\]]', '', first_line)[:200]
        
        if not first_line:
            continue
            
        # Heuristic classification based on keywords
        line_lower = first_line.lower()
        htype = "other"
        
        if any(w in line_lower for w in ["stop", "wrong", "brutal", "don't", "fail", "nobody", "truth", "lie"]):
            htype = "contrarian"
        elif any(w in line_lower for w in ["i built", "i was", "years ago", "my story", "how i", "we started", "behind the scenes"]):
            htype = "story"
        elif any(w in line_lower for w in ["%", "$", "10", "100", "500", "million", "data", "analys", "case study", "formula"]):
            htype = "data"
        elif any(w in line_lower for w in ["analyzed", "lessons", "framework", "rules", "system", "blueprint"]):
            htype = "authority"
        elif any(w in line_lower for w in ["here is how", "why", "secret", "curious", "loops", "want to know"]):
            htype = "curiosity-loop"
        elif any(w in line_lower for w in ["will", "future", "prediction", "trends", "2026", "2027", "next decade"]):
            htype = "prediction"
            
        counts[htype] += 1
        
        # Extract the top 15 highest-performing posts as verbatim hook library entries
        if len(extracted_hooks) < 15 and len(first_line) > 15:
            extracted_hooks.append({
                "text": first_line,
                "type": htype,
                "likes": post.likes or 0,
                "comments": post.comments or 0,
                "post_id": str(post.id)
            })

    # Compile distribution percentages
    total = sum(counts.values()) or 1
    distribution = {t: round(counts[t] / total, 2) for t in hook_types}
    
    # Ensure there is a baseline distribution if counts were 0
    if sum(distribution.values()) == 0:
        distribution = {
            "contrarian": 0.35,
            "story": 0.20,
            "data": 0.15,
            "authority": 0.15,
            "curiosity-loop": 0.10,
            "prediction": 0.05
        }

    return {
        "distribution": distribution,
        "extracted_hooks": extracted_hooks
    }


def _run_llm_analysis(posts: List[Any], platform: str, handle: str) -> Dict[str, Any]:
    gemini_key = getattr(settings, "GEMINI_API_KEY", "")
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    # Gather first lines from top 30 posts to send to LLM
    sorted_posts = sorted(posts, key=lambda p: (p.likes or 0), reverse=True)[:30]
    input_examples = []
    for idx, p in enumerate(sorted_posts):
        text = (p.content_text or "").strip()
        if text:
            first_line = text.split('\n')[0].strip()
            input_examples.append(f"Post {idx} (ID: {p.id}, Likes: {p.likes}): \"{first_line}\"")
            
    input_text = "\n".join(input_examples)

    system_instruction = (
        "You are an expert copywriting analyzer. Your task is to analyze the hooks (first lines) of a creator's posts.\n"
        "Group hooks into types: 'contrarian', 'story', 'data', 'authority', 'curiosity-loop', 'prediction', or 'other'.\n"
        "Calculate a distribution dictionary (must sum to 1.0) and identify the strongest hooks verbatim.\n"
        "Return ONLY a valid JSON object matching this schema:\n"
        "{\n"
        "  \"distribution\": {\n"
        "    \"contrarian\": float, \"story\": float, \"data\": float, \"authority\": float, \"curiosity-loop\": float, \"prediction\": float, \"other\": float\n"
        "  },\n"
        "  \"extracted_hooks\": [\n"
        "    {\"text\": \"verbatim hook text\", \"type\": \"type_string\", \"post_id\": \"id_string\"}\n"
        "  ]\n"
        "}\n"
        "Do not include markdown markers or backticks in the response."
    )
    user_prompt = f"Analyze the following hooks for creator @{handle} on {platform}:\n\n{input_text}"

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

    # Clean any JSON codeblock formatting if present
    content = re.sub(r"^```json\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    
    data = json.loads(content)
    
    # Map likes and comments back into the extracted hooks from database references
    posts_by_id = {str(p.id): p for p in posts}
    posts_by_index = {f"Post {idx}": p for idx, p in enumerate(sorted_posts)}
    posts_by_idx_num = {str(idx): p for idx, p in enumerate(sorted_posts)}
    
    for h in data.get("extracted_hooks", []):
        raw_id = str(h.get("post_id", "")).strip()
        p_obj = posts_by_id.get(raw_id)
        if not p_obj:
            uuid_match = re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', raw_id.lower())
            if uuid_match:
                p_obj = posts_by_id.get(uuid_match.group(0))
        if not p_obj:
            p_obj = posts_by_index.get(raw_id)
        if not p_obj:
            p_obj = posts_by_idx_num.get(raw_id)
            
        if p_obj:
            h["post_id"] = str(p_obj.id)
            h["likes"] = p_obj.likes if p_obj.likes is not None else 0
            h["comments"] = p_obj.comments if p_obj.comments is not None else 0
        else:
            h["post_id"] = None
            h["likes"] = 0
            h["comments"] = 0
            
    return data
