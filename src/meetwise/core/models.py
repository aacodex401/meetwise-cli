"""Data models for meeting intelligence."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class Decision(BaseModel):
    """A decision made during the meeting."""
    id: str = Field(description="Unique identifier")
    decision: str = Field(description="What was decided")
    context: Optional[str] = Field(None, description="Why/background")
    mentioned_by: str = Field(default="Unknown", description="Speaker name")
    timestamp_seconds: Optional[int] = Field(None, description="Approximate time in recording")
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")
    tags: list[str] = Field(default_factory=list, description="Categories")


class ActionItem(BaseModel):
    """An action item or task assigned."""
    id: str = Field(description="Unique identifier")
    action: str = Field(description="Specific task description")
    owner: str = Field(default="Unassigned", description="Person responsible")
    due_date: Optional[str] = Field(None, description="Due date YYYY-MM-DD")
    mentioned_by: str = Field(default="Unknown", description="Who raised it")
    timestamp_seconds: Optional[int] = Field(None, description="Approximate time")
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")
    priority: str = Field(default="medium", description="low/medium/high")
    tags: list[str] = Field(default_factory=list, description="Categories")


class Blocker(BaseModel):
    """A blocker or impediment identified."""
    id: str = Field(description="Unique identifier")
    blocker: str = Field(description="What's blocking progress")
    affects: Optional[str] = Field(None, description="What project/task")
    mentioned_by: str = Field(default="Unknown", description="Speaker")
    timestamp_seconds: Optional[int] = Field(None, description="Approximate time")
    severity: str = Field(default="medium", description="low/medium/high")
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")
    tags: list[str] = Field(default_factory=list, description="Categories")


class OpenQuestion(BaseModel):
    """An open question that needs answering."""
    id: str = Field(description="Unique identifier")
    question: str = Field(description="The question posed")
    context: Optional[str] = Field(None, description="Why it matters")
    directed_to: str = Field(default="Team", description="Person or team")
    mentioned_by: str = Field(default="Unknown", description="Speaker")
    timestamp_seconds: Optional[int] = Field(None, description="Approximate time")
    answered: bool = Field(default=False, description="Was it answered in meeting")
    confidence: float = Field(ge=0.0, le=1.0, description="Extraction confidence")
    tags: list[str] = Field(default_factory=list, description="Categories")


class MeetingMetadata(BaseModel):
    """Metadata about the meeting."""
    source_file: Optional[str] = Field(None, description="Original audio file")
    duration_seconds: Optional[int] = Field(None, description="Meeting duration")
    processed_at: datetime = Field(default_factory=datetime.utcnow)
    whisper_model: str = Field(default="medium", description="Model used")
    llm_model: str = Field(default="gemma3:12b", description="LLM used")


class Summary(BaseModel):
    """Summary statistics."""
    total_decisions: int = 0
    total_actions: int = 0
    total_blockers: int = 0
    total_questions: int = 0
    high_confidence_count: int = 0
    needs_review_count: int = 0


class MeetingIntelligence(BaseModel):
    """Complete meeting intelligence extraction result."""
    metadata: MeetingMetadata = Field(default_factory=MeetingMetadata)
    decisions: list[Decision] = Field(default_factory=list)
    action_items: list[ActionItem] = Field(default_factory=list)
    blockers: list[Blocker] = Field(default_factory=list)
    open_questions: list[OpenQuestion] = Field(default_factory=list)
    summary: Summary = Field(default_factory=Summary)
    raw_transcript: Optional[str] = Field(None, description="Original transcript")
    
    def compute_summary(self) -> None:
        """Compute summary statistics."""
        all_items = self.decisions + self.action_items + self.blockers + self.open_questions
        high_conf = [i for i in all_items if i.confidence >= 0.8]
        low_conf = [i for i in all_items if i.confidence < 0.6]
        
        self.summary = Summary(
            total_decisions=len(self.decisions),
            total_actions=len(self.action_items),
            total_blockers=len(self.blockers),
            total_questions=len(self.open_questions),
            high_confidence_count=len(high_conf),
            needs_review_count=len(low_conf),
        )
