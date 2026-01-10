"""Domain Pipeline Definitions"""
from typing import Any, Optional, Protocol, runtime_checkable
from dataclasses import dataclass
from .constants import ProcessingStage
from .models import ProcessingContext

@dataclass
class StageResult:
    """Result from a pipeline stage execution."""
    success: bool
    stage: ProcessingStage
    data: Any = None
    error: Optional[str] = None

@runtime_checkable
class PipelineStageProtocol(Protocol):
    """Protocol for an isolated pipeline processing stage."""
    name: str 
    stage_type: ProcessingStage 
    
    def execute(self, ctx: ProcessingContext) -> StageResult:
        """Execute the stage logic."""
        ...
