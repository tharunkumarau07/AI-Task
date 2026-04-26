# AI Lead Management System

A production-ready AI feature for classifying leads and generating personalized responses — built as a real SaaS microservice.

---

## What Problem This Solves

Sales teams waste time manually triaging leads. This system uses Claude AI to:
1. **Classify** every lead as HOT, WARM, or COLD in real-time
2. **Generate** a personalized first-touch response tailored to urgency and budget
3. **Route** different content types to the right AI provider
4. **Recover gracefully** from API failures using retry + fallback logic

---

## Architecture

```
User Form / CRM
      ↓
POST /process-lead
      ↓
Input Validation (Pydantic)
      ↓
AI Classifier (Claude) ──→ HOT / WARM / COLD
      ↓
AI Responder (Claude) ──→ Personalized message
      ↓
Fallback Check (retry × 2 → rule-based template)
      ↓
JSON Response
```

---

## Features

| Feature | Module |
|---|---|
| Lead Classification (HOT/WARM/COLD) | `ai/classifier.py` |
| Personalized Response Generation | `ai/responder.py` |
| Multi-AI Provider Routing | `ai/router.py` |
| Retry + Fallback Handling | `ai/fallback.py` |
| Similarity Search (Embeddings) | `services/embedding.py` |
| LLM API Wrapper | `services/llm_service.py` |

---

## Setup

### 1. Clone and install

```bash
git clone <repo>
cd ai-lead-system
pip install -r requirements.txt
```

### 2. Set your API key

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Or create a `.env` file:
```
MISTRALAI_API_KEY=your_key_here
```

### 3. Run the server

```bash
python app.py
```

Server starts at: `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

---

## API Usage

### `POST /process-lead`

**Request:**
```json
{
  "name": "John Smith",
  "email": "john@acme.com",
  "message": "Need urgent AI deployment. Budget approved.",
  "budget": "$10,000",
  "timeline": "ASAP",
  "company": "Acme Corp"
}
```

**Response:**
```json
{
  "category": "HOT",
  "reason": "Urgent timeline with approved high budget",
  "response": "Hi John, we're ready to move immediately — let's schedule a call today to get Acme Corp set up right away!"
}
```

---

## Design Decisions

- **MISTRAL-AI**: Better at following structured JSON output for classification
- **Retry × 2 before fallback**: Transient API errors are common; retry avoids unnecessary fallback noise
- **Rule-based fallback**: Ensures zero downtime even if AI is unavailable
- **Pydantic validation**: Catches malformed inputs before they reach the LLM (saves tokens + money)
- **Prompt files (not hardcoded)**: Makes it easy for non-engineers to iterate on prompts without code changes

---

## Project Structure

```
ai-lead-system/
├── app.py                  # FastAPI entrypoint
├── ai/
│   ├── classifier.py       # Lead classification
│   ├── responder.py        # Response generation
│   ├── router.py           # Multi-AI provider routing
│   └── fallback.py         # Retry + fallback logic
├── prompts/
│   ├── classification.txt  # Classification system prompt
│   └── response.txt        # Response generation prompt
├── services/
│   ├── llm_service.py      # Claude API wrapper
│   └── embedding.py        # Vector embeddings + similarity search
├── models/
│   └── schemas.py          # Pydantic request/response models
├── data/
│   └── sample_inputs.json  # Test cases
├── utils/
│   └── helpers.py          # Utilities
└── requirements.txt
```
