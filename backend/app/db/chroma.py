import os
import logging
import chromadb
from typing import List, Dict, Any
from uuid import UUID
from app.config import settings

logger = logging.getLogger(__name__)

# Persistent database storage path
CHROMA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "chroma_db")
os.makedirs(CHROMA_PATH, exist_ok=True)

client = chromadb.PersistentClient(path=CHROMA_PATH)

def get_collection():
    """
    Returns the creator_posts collection.
    Configures Gemini, OpenAI, or local dummy embeddings based on configured keys.
    Uses separate collection names to avoid dimension conflicts.
    """
    gemini_key = getattr(settings, "GEMINI_API_KEY", None)
    has_gemini = gemini_key and gemini_key != "placeholder" and gemini_key.strip()
    
    openai_key = getattr(settings, "OPENAI_API_KEY", None)
    has_openai = openai_key and openai_key != "sk-proj-placeholder" and openai_key.strip()

    if has_gemini:
        try:
            class GeminiEmbeddingFunction:
                def __init__(self, api_key: str):
                    from google import genai
                    self.client = genai.Client(api_key=api_key)
                
                def __call__(self, input: List[str]) -> List[List[float]]:
                    if not input:
                        return []
                    response = self.client.models.embed_content(
                        model="gemini-embedding-001",
                        contents=input
                    )
                    return [emb.values for emb in response.embeddings]

            embedding_function = GeminiEmbeddingFunction(api_key=gemini_key)
            logger.info("Using Gemini native embeddings for ChromaDB")
            return client.get_or_create_collection(
                name="creator_posts_gemini",
                embedding_function=embedding_function
            )
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini embedding function: {e}. Falling back to local.")

    elif has_openai:
        try:
            from chromadb.utils import embedding_functions
            embedding_function = embedding_functions.OpenAIEmbeddingFunction(
                api_key=openai_key,
                model_name="text-embedding-3-small"
            )
            logger.info("Using OpenAI embeddings for ChromaDB")
            return client.get_or_create_collection(
                name="creator_posts_openai",
                embedding_function=embedding_function
            )
        except Exception as e:
            logger.warning(f"Failed to initialize OpenAI embedding function: {e}. Falling back to local.")

    # Bulletproof offline fallback for developer sandbox
    class DummyEmbeddingFunction:
        def __call__(self, input: List[str]) -> List[List[float]]:
            # Return static mocked vector dimension
            return [[0.1] * 384 for _ in input]
            
    logger.info("Using local dummy embeddings for ChromaDB")
    return client.get_or_create_collection(
        name="creator_posts_local",
        embedding_function=DummyEmbeddingFunction()
    )


def add_posts_to_vector_db(posts: List[Any]):
    """
    Upserts post content and metadata into ChromaDB.
    """
    if not posts:
        return

    collection = get_collection()
    
    ids = []
    documents = []
    metadatas = []
    
    for post in posts:
        content = post.content_text or ""
        if not content.strip():
            continue
            
        ids.append(str(post.id))
        documents.append(content)
        metadatas.append({
            "creator_id": str(post.creator_id),
            "format_type": post.format_type,
            "platform_post_id": post.platform_post_id or ""
        })
        
    if ids:
        collection.upsert(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        logger.info(f"Successfully upserted {len(ids)} posts to ChromaDB.")


def query_similar_posts(creator_id: UUID, query: str, limit: int = 5) -> List[Dict[str, Any]]:
    """
    Searches ChromaDB for posts similar to the query, filtered by creator_id.
    """
    collection = get_collection()
    
    try:
        results = collection.query(
            query_texts=[query],
            n_results=limit,
            where={"creator_id": str(creator_id)}
        )
        
        posts = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            ids = results["ids"][0]
            metadatas = results["metadatas"][0]
            distances = results.get("distances", [[]])[0]
            
            for i in range(len(docs)):
                posts.append({
                    "id": ids[i],
                    "content_text": docs[i],
                    "metadata": metadatas[i],
                    "distance": distances[i] if i < len(distances) else 0.0
                })
        return posts
    except Exception as e:
        logger.error(f"Error querying ChromaDB vector store: {e}")
        return []
