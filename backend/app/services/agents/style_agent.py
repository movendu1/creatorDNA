import re
import logging
from typing import List, Dict, Any

logger = logging.getLogger(__name__)

def analyze_writing_style(posts: List[Any], handle: str) -> Dict[str, Any]:
    """
    Computes average sentence length, paragraph length, reading level,
    emoji rate, line breaks, and dominant formatting.
    Returns:
        {
            "average_sentence_length": float,
            "average_paragraph_length": float,
            "vocabulary_complexity": str,       # low, medium, high
            "reading_level": float,              # Flesch-Kincaid Grade
            "emoji_usage_rate": float,           # percentage (0.0 to 1.0)
            "line_break_frequency": float,       # average line breaks per post
            "dominant_formatting": str          # short punchy lines, long-form paragraphs, mixed
        }
    """
    if not posts:
        return {
            "average_sentence_length": 12.0,
            "average_paragraph_length": 1.5,
            "vocabulary_complexity": "medium",
            "reading_level": 7.5,
            "emoji_usage_rate": 0.20,
            "line_break_frequency": 5.0,
            "dominant_formatting": "short punchy lines"
        }

    total_words = 0
    total_sentences = 0
    total_paragraphs = 0
    total_line_breaks = 0
    posts_with_emojis = 0
    
    # Emoji regex matcher
    emoji_pattern = re.compile(r'[\u2600-\u27BF]|[\uE000-\uF8FF]|\uD83C[\uDC00-\uDFFF]|\uD83D[\uDC00-\uDFFF]|[\u2011-\u26FF]|\uD83E[\uDD10-\uDDFF]')

    for post in posts:
        content = (post.content_text or "").strip()
        if not content:
            continue
            
        # Line breaks count
        breaks = content.count('\n')
        total_line_breaks += breaks
        
        # Check emoji
        if emoji_pattern.search(content):
            posts_with_emojis += 1
            
        # Word count
        words = content.split()
        total_words += len(words)
        
        # Sentences count (splitting on standard sentence terminations)
        sentences = [s for s in re.split(r'[.!?]+', content) if s.strip()]
        total_sentences += len(sentences)
        
        # Paragraphs count (splitting on double line breaks)
        paragraphs = [p for p in content.split('\n\n') if p.strip()]
        total_paragraphs += len(paragraphs)

    # Prevent division by zero
    total_posts = len(posts)
    avg_sentence_len = round(total_words / max(total_sentences, 1), 1)
    avg_paragraph_len = round(total_words / max(total_paragraphs, 1), 1)
    emoji_rate = round(posts_with_emojis / total_posts, 2)
    avg_line_breaks = round(total_line_breaks / total_posts, 1)
    
    # Determine dominant formatting style
    # If a creator has very short paragraphs (avg < 25 words), they write in "short punchy lines"
    if avg_paragraph_len < 25:
        dominant_formatting = "short punchy lines"
    elif avg_paragraph_len > 60:
        dominant_formatting = "long-form paragraphs"
    else:
        dominant_formatting = "mixed storytelling"

    # Reading Level (Flesch-Kincaid grade level estimate)
    # FK = 0.39 * (total_words/total_sentences) + 11.8 * (total_syllables/total_words) - 15.59
    # We can estimate syllables simply by counting vowels as a heuristic:
    vowel_count = sum(len(re.findall(r'[aeiouy]', w.lower())) for p in posts for w in (p.content_text or "").split())
    syllables_per_word = vowel_count / max(total_words, 1)
    # Limit syllables between 1.1 and 1.8 for english words
    syllables_per_word = max(1.1, min(1.8, syllables_per_word))
    
    fk_grade = 0.39 * avg_sentence_len + 11.8 * syllables_per_word - 15.59
    fk_grade = round(max(3.0, min(16.0, fk_grade)), 1)
    
    # Vocabulary complexity based on syllables per word
    if syllables_per_word > 1.5:
        vocab = "high"
    elif syllables_per_word > 1.3:
        vocab = "medium"
    else:
        vocab = "low"

    return {
        "average_sentence_length": avg_sentence_len,
        "average_paragraph_length": avg_paragraph_len,
        "vocabulary_complexity": vocab,
        "reading_level": fk_grade,
        "emoji_usage_rate": emoji_rate,
        "line_break_frequency": avg_line_breaks,
        "dominant_formatting": dominant_formatting
    }
