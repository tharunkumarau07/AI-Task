from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Any
from enum import Enum


class LeadCategory(str, Enum):
    HOT = "HOT"
    WARM = "WARM"
    COLD = "COLD"


class LeadInput(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, example="John")
    email: EmailStr = Field(..., example="john@test.com")
    message: str = Field(..., min_length=5, max_length=2000, example="Need urgent help")
    budget: Optional[str] = Field(None, example="5000")
    timeline: Optional[str] = Field(None, example="ASAP")
    company: Optional[str] = Field(None, example="Acme Corp")
    phone: Optional[str] = Field(None, example="+1-555-0100")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "John",
                "email": "john@test.com",
                "message": "Need urgent help with AI deployment",
                "budget": "5000",
                "timeline": "ASAP",
            }
        }


class LeadOutput(BaseModel):
    category: LeadCategory
    reason: str
    response: str

    class Config:
        json_schema_extra = {
            "example": {
                "category": "HOT",
                "reason": "Urgent + high budget",
                "response": "Hi John, we can help you immediately...",
            }
        }


CONTENT_TYPES = ["text", "image", "video", "voice", "code"]


class ContentRequest(BaseModel):
    type: str = Field(..., example="image", description="One of: text, image, video, voice, code")
    prompt: str = Field(..., min_length=3, max_length=1000, example="A modern SaaS dashboard UI")

    class Config:
        json_schema_extra = {
            "example": {
                "type": "image",
                "prompt": "A modern SaaS dashboard UI",
            }
        }


class ContentResponse(BaseModel):
    content_type: str
    routed_to: str
    model_used: str
    routing_reason: str
    result: str



class SimilarityRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=500, example="marketing funnel template")
    top_k: int = Field(default=3, ge=1, le=10, example=3)

    class Config:
        json_schema_extra = {
            "example": {
                "query": "marketing funnel template",
                "top_k": 3,
            }
        }


class SimilarityResponse(BaseModel):
    query: str
    results: List[Any]



class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: float

    class Config:
        json_schema_extra = {
            "example": {
                "status": "ok",
                "version": "1.0.0",
                "uptime_seconds": 42.3,
            }
        }



class ClassificationOnly(BaseModel):
    category: LeadCategory
    reason: str
