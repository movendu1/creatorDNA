import operator
import logging
from typing import TypedDict, Annotated, Dict, Any, List
from uuid import UUID
from langgraph.graph import StateGraph, END

from app.db.session import SessionLocal
from app.models.models import Creator, Post, CreatorAnalysis, Hook, Framework, IngestionJob
from app.db.chroma import add_posts_to_vector_db

from app.services.agents.hook_agent import analyze_hooks
from app.services.agents.style_agent import analyze_writing_style
from app.services.agents.story_agent import analyze_storytelling
from app.services.agents.psych_agent import analyze_psychology
from app.services.agents.audience_agent import analyze_audience
from app.services.agents.engagement_agent import analyze_engagement

logger = logging.getLogger(__name__)

# 1. Define LangGraph Pipeline State
class PipelineState(TypedDict):
    creator_id: UUID
    job_id: UUID
    status: str
    results: Annotated[Dict[str, Any], operator.ior]


# 2. Define Node Actions
def run_ingest_embeddings(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        add_posts_to_vector_db(posts)
        
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        if creator:
            creator.status = "analyzing_embeddings"
            db.commit()
            
        return {"status": "analyzing_embeddings", "results": {}}
    finally:
        db.close()


def run_hook_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        if creator:
            creator.status = "analyzing_hooks"
            db.commit()
            
        res = analyze_hooks(posts, creator.platform if creator else "linkedin", creator.handle if creator else "handle")
        return {"results": {"hook": res}}
    finally:
        db.close()


def run_style_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        if creator:
            creator.status = "analyzing_writing_style"
            db.commit()
            
        res = analyze_writing_style(posts, creator.handle if creator else "handle")
        return {"results": {"writing_style": res}}
    finally:
        db.close()


def run_story_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        if creator:
            creator.status = "analyzing_storytelling"
            db.commit()
            
        res = analyze_storytelling(posts, creator.handle if creator else "handle")
        return {"results": {"storytelling": res}}
    finally:
        db.close()


def run_psych_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        if creator:
            creator.status = "analyzing_psychology"
            db.commit()
            
        res = analyze_psychology(posts, creator.handle if creator else "handle")
        return {"results": {"psychology": res}}
    finally:
        db.close()


def run_audience_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        if creator:
            creator.status = "analyzing_audience"
            db.commit()
            
        res = analyze_audience(posts, creator.platform if creator else "linkedin", creator.handle if creator else "handle")
        return {"results": {"audience": res}}
    finally:
        db.close()


def run_engagement_analyzer(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    db = SessionLocal()
    try:
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        posts = db.query(Post).filter(Post.creator_id == creator_id).all()
        
        res = analyze_engagement(posts, creator.handle if creator else "handle")
        return {"results": {"engagement": res}}
    finally:
        db.close()


def run_compile_results(state: PipelineState) -> Dict[str, Any]:
    creator_id = state["creator_id"]
    results = state["results"]
    db = SessionLocal()
    try:
        # Avoid duplicate data entries on re-runs
        db.query(CreatorAnalysis).filter(CreatorAnalysis.creator_id == creator_id).delete()
        db.query(Hook).filter(Hook.creator_id == creator_id).delete()
        db.query(Framework).filter(Framework.creator_id == creator_id).delete()
        
        # 1. Persist analysis outputs
        for agent_type, res in results.items():
            analysis = CreatorAnalysis(
                creator_id=creator_id,
                agent_type=agent_type,
                result=res
            )
            db.add(analysis)
            
        # 2. Persist verbatim hooks
        hook_data = results.get("hook", {})
        extracted_hooks = hook_data.get("extracted_hooks", [])
        for h in extracted_hooks:
            raw_post_id = h.get("post_id")
            parsed_uuid = None
            if raw_post_id:
                try:
                    parsed_uuid = UUID(str(raw_post_id))
                except Exception as e:
                    logger.warning(f"Invalid post_id UUID string '{raw_post_id}' in extracted hooks: {e}")
                    parsed_uuid = None

            db_hook = Hook(
                creator_id=creator_id,
                hook_text=h.get("text", ""),
                hook_type=h.get("type", "other"),
                post_id=parsed_uuid,
                frequency_score=float(hook_data.get("distribution", {}).get(h.get("type", "other"), 0.0))
            )
            db.add(db_hook)
            
        # 3. Formulate and persist frameworks
        posts = db.query(Post).filter(Post.creator_id == creator_id).order_by(Post.likes.desc()).all()
        example_post_id_a = posts[0].id if len(posts) > 0 else None
        example_post_id_b = posts[1].id if len(posts) > 1 else None

        fw_a = Framework(
            creator_id=creator_id,
            name="The Actionable Story Blueprint",
            steps=["Hook (Curiosity Loop)", "Inciting Incident (Context)", "Core Narrative (Conflict)", "Key Takeaway (Actionable Lesson)", "Call to Action"],
            example_post_id=example_post_id_a
        )
        db.add(fw_a)
        
        fw_b = Framework(
            creator_id=creator_id,
            name="The Contrarian Perspective Model",
            steps=["Contrarian Statement (Hook)", "The Common Myth Exposed", "Evidence / Data Breakdown", "The New Paradigm", "Simple Application Step"],
            example_post_id=example_post_id_b
        )
        db.add(fw_b)
        
        creator = db.query(Creator).filter(Creator.id == creator_id).first()
        if creator:
            creator.status = "completed"
            
        db.commit()
        return {"status": "completed"}
    except Exception as e:
        db.rollback()
        logger.error(f"Error compiling analysis results: {e}")
        raise e
    finally:
        db.close()


# 3. Assemble and compile StateGraph workflow
workflow = StateGraph(PipelineState)

# Nodes declaration
workflow.add_node("ingest_embeddings", run_ingest_embeddings)
workflow.add_node("hook_analyzer", run_hook_analyzer)
workflow.add_node("writing_style_analyzer", run_style_analyzer)
workflow.add_node("storytelling_analyzer", run_story_analyzer)
workflow.add_node("psychology_analyzer", run_psych_analyzer)
workflow.add_node("audience_analyzer", run_audience_analyzer)
workflow.add_node("engagement_analyzer", run_engagement_analyzer)
workflow.add_node("compile_results", run_compile_results)

# Edges configuration
workflow.set_entry_point("ingest_embeddings")

# Ingestion -> Analyzers in parallel
workflow.add_edge("ingest_embeddings", "hook_analyzer")
workflow.add_edge("ingest_embeddings", "writing_style_analyzer")
workflow.add_edge("ingest_embeddings", "storytelling_analyzer")
workflow.add_edge("ingest_embeddings", "psychology_analyzer")
workflow.add_edge("ingest_embeddings", "audience_analyzer")
workflow.add_edge("ingest_embeddings", "engagement_analyzer")

# Analyzers -> Compiler
workflow.add_edge("hook_analyzer", "compile_results")
workflow.add_edge("writing_style_analyzer", "compile_results")
workflow.add_edge("storytelling_analyzer", "compile_results")
workflow.add_edge("psychology_analyzer", "compile_results")
workflow.add_edge("audience_analyzer", "compile_results")
workflow.add_edge("engagement_analyzer", "compile_results")

# Compiler -> End
workflow.add_edge("compile_results", END)

pipeline = workflow.compile()


def execute_analysis_pipeline(creator_id: UUID, job_id: UUID):
    """
    Invokes the LangGraph pipeline asynchronously in a background worker context.
    """
    logger.info(f"Triggering LangGraph analysis pipeline for creator {creator_id}")
    initial_state = {
        "creator_id": creator_id,
        "job_id": job_id,
        "status": "pending",
        "results": {}
    }
    
    try:
        pipeline.invoke(initial_state)
        logger.info(f"LangGraph analysis pipeline completed successfully for creator {creator_id}")
    except Exception as e:
        logger.error(f"Failed to execute analysis pipeline for creator {creator_id}: {e}", exc_info=True)
        db = SessionLocal()
        try:
            creator = db.query(Creator).filter(Creator.id == creator_id).first()
            if creator:
                creator.status = "failed"
            
            # Also update the IngestionJob with the actual analysis pipeline failure message
            job = db.query(IngestionJob).filter(IngestionJob.id == job_id).first()
            if job:
                job.status = "failed"
                job.error_message = f"Analysis Pipeline Exception [{type(e).__name__}]: {str(e)}"
            
            db.commit()
        finally:
            db.close()
