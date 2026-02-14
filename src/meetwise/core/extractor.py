"""Extract meeting insights using LLM."""

import json
import httpx
from typing import Optional

from meetwise.core.models import (
    MeetingIntelligence,
    Decision,
    ActionItem,
    Blocker,
    OpenQuestion,
    MeetingMetadata,
)

# Ollama API endpoint
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DEFAULT_MODEL = "gemma3:12b"

EXTRACTION_PROMPT = """You are a meeting intelligence analyst. Extract key information from the transcript below.

ANALYSIS PROCESS:
1. Read through the entire transcript
2. Identify explicit commitments, decisions, and questions
3. Determine ownership from context (who volunteered, who was assigned)
4. Rate your confidence based on clarity of the statement

TRANSCRIPT:
{transcript}

Extract the following in JSON format. Return ONLY valid JSON, no markdown formatting or code blocks:

{{
  "decisions": [
    {{
      "id": "dec_001",
      "decision": "what was decided",
      "context": "why/background if mentioned",
      "mentioned_by": "speaker name or Unknown",
      "confidence": 0.0-1.0
    }}
  ],
  "action_items": [
    {{
      "id": "act_001",
      "action": "specific task description",
      "owner": "person responsible or Unassigned",
      "due_date": "YYYY-MM-DD or null",
      "mentioned_by": "who raised it",
      "confidence": 0.0-1.0,
      "priority": "low/medium/high"
    }}
  ],
  "blockers": [
    {{
      "id": "blk_001",
      "blocker": "what's blocking progress",
      "affects": "what project/task",
      "mentioned_by": "speaker",
      "severity": "low/medium/high",
      "confidence": 0.0-1.0
    }}
  ],
  "open_questions": [
    {{
      "id": "qst_001",
      "question": "the question posed",
      "context": "why it matters",
      "directed_to": "person or Team",
      "mentioned_by": "speaker",
      "answered": false,
      "confidence": 0.0-1.0
    }}
  ]
}}

CONFIDENCE SCORING GUIDE:
- 1.0: Explicit statement ("I'll do X by Friday")
- 0.7-0.9: Strong implication ("Let's move forward with option B")
- 0.4-0.6: Weak signal ("Maybe we should consider...")
- <0.4: Ambiguous or unclear

If there are no items for a category, use an empty array [].
Return ONLY the JSON object, nothing else."""


def call_ollama(prompt: str, model: str = DEFAULT_MODEL) -> str:
    """Call Ollama API for text generation."""
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,  # Low temp for consistent structured output
            "num_predict": 4096,
        }
    }
    
    response = httpx.post(
        OLLAMA_URL,
        json=payload,
        timeout=300.0,  # 5 min timeout for long transcripts
    )
    response.raise_for_status()
    
    return response.json()["response"]


def parse_llm_response(response: str) -> dict:
    """Parse LLM response to JSON, handling common issues."""
    # Strip markdown code blocks if present
    text = response.strip()
    if text.startswith("```json"):
        text = text[7:]
    if text.startswith("```"):
        text = text[3:]
    if text.endswith("```"):
        text = text[:-3]
    text = text.strip()
    
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        # Try to find JSON in response
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
        raise ValueError(f"Could not parse JSON from response: {e}")


def extract_insights(
    transcript: str,
    model: str = DEFAULT_MODEL,
) -> MeetingIntelligence:
    """
    Extract meeting insights from transcript using LLM.
    
    Args:
        transcript: Meeting transcript text
        model: Ollama model to use
    
    Returns:
        MeetingIntelligence with extracted items
    """
    prompt = EXTRACTION_PROMPT.format(transcript=transcript)
    
    response = call_ollama(prompt, model=model)
    data = parse_llm_response(response)
    
    # Build result
    result = MeetingIntelligence(
        metadata=MeetingMetadata(llm_model=model),
        raw_transcript=transcript,
    )
    
    # Parse decisions
    for d in data.get("decisions", []):
        result.decisions.append(Decision(
            id=d.get("id", f"dec_{len(result.decisions)+1:03d}"),
            decision=d.get("decision", ""),
            context=d.get("context"),
            mentioned_by=d.get("mentioned_by", "Unknown"),
            confidence=float(d.get("confidence", 0.5)),
            tags=d.get("tags", []),
        ))
    
    # Parse action items
    for a in data.get("action_items", []):
        result.action_items.append(ActionItem(
            id=a.get("id", f"act_{len(result.action_items)+1:03d}"),
            action=a.get("action", ""),
            owner=a.get("owner", "Unassigned"),
            due_date=a.get("due_date"),
            mentioned_by=a.get("mentioned_by", "Unknown"),
            confidence=float(a.get("confidence", 0.5)),
            priority=a.get("priority", "medium"),
            tags=a.get("tags", []),
        ))
    
    # Parse blockers
    for b in data.get("blockers", []):
        result.blockers.append(Blocker(
            id=b.get("id", f"blk_{len(result.blockers)+1:03d}"),
            blocker=b.get("blocker", ""),
            affects=b.get("affects"),
            mentioned_by=b.get("mentioned_by", "Unknown"),
            severity=b.get("severity", "medium"),
            confidence=float(b.get("confidence", 0.5)),
            tags=b.get("tags", []),
        ))
    
    # Parse open questions
    for q in data.get("open_questions", []):
        result.open_questions.append(OpenQuestion(
            id=q.get("id", f"qst_{len(result.open_questions)+1:03d}"),
            question=q.get("question", ""),
            context=q.get("context"),
            directed_to=q.get("directed_to", "Team"),
            mentioned_by=q.get("mentioned_by", "Unknown"),
            answered=q.get("answered", False),
            confidence=float(q.get("confidence", 0.5)),
            tags=q.get("tags", []),
        ))
    
    # Compute summary
    result.compute_summary()
    
    return result
