import time
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from models.schemas import (
    LeadInput, LeadOutput,
    ContentRequest, ContentResponse,
    SimilarityRequest, SimilarityResponse,
    HealthResponse,
)
from ai.fallback import safe_classify, safe_respond
from ai.router import route_request
from services.embedding import search_similar, seed_sample_leads
from services.llm_service import call_llm

START_TIME = time.time()

app = FastAPI(
    title="AI Lead Management System",
    description="Classifies leads, generates responses, routes AI providers, and searches similar content.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    await seed_sample_leads()


@app.post(
    "/process-lead",
    response_model=LeadOutput,
    summary="Classify a lead and generate a personalised response",
    tags=["Core"],
)
async def process_lead(lead: LeadInput):

    classification = await safe_classify(lead.dict())
    if not classification:
        raise HTTPException(status_code=500, detail="Classification failed after retries")

    response_text = await safe_respond(lead.dict(), classification)
    if not response_text:
        raise HTTPException(status_code=500, detail="Response generation failed after retries")

    return LeadOutput(
        category=classification["category"],
        reason=classification["reason"],
        response=response_text,
    )


@app.post(
    "/generate-content",
    response_model=ContentResponse,
    summary="Route a generation request to the correct AI provider",
    tags=["Routing"],
)
async def generate_content(req: ContentRequest):
    
    route = route_request(req.type)

    if req.type in ("text", "code"):
        system = (
            "You are an expert coder. Respond with clean, commented code only."
            if req.type == "code"
            else "You are a helpful creative assistant."
        )
        generated = await call_llm(req.prompt, system=system)
        return ContentResponse(
            content_type=req.type,
            routed_to=route["provider"],
            model_used=route["model"],
            routing_reason=route["reason"],
            result=generated,
        )

    mock_results = {
        "image": f"[Image generated via {route['model']}] — A visual matching: \"{req.prompt}\"",
        "video": f"[Video script produced via {route['model']}] — Storyboard for: \"{req.prompt}\"",
        "voice": f"[Audio transcribed via {route['model']}] — Transcript for: \"{req.prompt}\"",
    }

    return ContentResponse(
        content_type=req.type,
        routed_to=route["provider"],
        model_used=route["model"],
        routing_reason=route["reason"],
        result=mock_results.get(req.type, "Generated content here"),
    )



@app.post(
    "/similarity-search",
    response_model=SimilarityResponse,
    summary="Find leads or content similar to a query using vector embeddings",
    tags=["Search"],
)
async def similarity_search(req: SimilarityRequest):
   
    results = await search_similar(req.query, top_k=req.top_k)

    if not results:
        return SimilarityResponse(query=req.query, results=[])

    formatted = [
        {"id": doc_id, "score": round(score, 4), "text": text}
        for doc_id, score, text in results
    ]

    return SimilarityResponse(query=req.query, results=formatted)



@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    tags=["System"],
)
def health_check():
    """Returns service status and uptime for monitoring / load-balancer probes."""
    return HealthResponse(
        status="ok",
        version="1.0.0",
        uptime_seconds=round(time.time() - START_TIME, 1),
    )


@app.post("/classify-only", tags=["Core"], summary="Classify only, no response")
async def classify_only(lead: LeadInput):
    result = await safe_classify(lead.dict())
    if not result:
        raise HTTPException(status_code=500, detail="Classification failed")
    return result


if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
