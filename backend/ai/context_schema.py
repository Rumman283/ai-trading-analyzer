from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from uuid import UUID, uuid4
from datetime import datetime

class ImmutableBase(BaseModel):
    model_config = ConfigDict(frozen=True)

class MetadataSchema(ImmutableBase):
    context_id: UUID = Field(default_factory=uuid4)
    context_version: str = "1.0.0"
    schema_version: str = "1.0.0"
    pipeline_version: str = "1.0.0"
    symbol: str = "UNKNOWN"
    broker: str = "UNKNOWN"
    platform: str = "UNKNOWN"
    timeframe: str = "1m"
    timestamp: float = 0.0
    capture_timestamp: float = 0.0
    processing_timestamp: float = 0.0
    timezone: str = "UTC"

class ReadinessFlags(ImmutableBase):
    vision_ready: bool = False
    reasoning_ready: bool = False
    memory_ready: bool = False
    journal_ready: bool = False

class ImageReferences(ImmutableBase):
    chart_image_id: Optional[str] = None
    chart_hash: Optional[str] = None
    frame_id: Optional[str] = None
    future_image_reference: Optional[str] = None

class CandleSchema(ImmutableBase):
    open: float = 0.0
    high: float = 0.0
    low: float = 0.0
    close: float = 0.0
    volume: float = 0.0
    timestamp: float = 0.0

class HistoricalContext(ImmutableBase):
    recent_history: List[CandleSchema] = Field(default_factory=list)
    last_bos: Optional[Dict[str, Any]] = None
    last_choch: Optional[Dict[str, Any]] = None
    last_liquidity_sweep: Optional[Dict[str, Any]] = None
    last_order_block: Optional[Dict[str, Any]] = None

class EngineHealth(ImmutableBase):
    status: str = "unknown"
    latency: float = 0.0
    confidence: float = 0.0
    errors: List[str] = Field(default_factory=list)

class EngineSummary(ImmutableBase):
    market_structure: EngineHealth = Field(default_factory=EngineHealth)
    smc: EngineHealth = Field(default_factory=EngineHealth)
    indicator: EngineHealth = Field(default_factory=EngineHealth)
    decision: EngineHealth = Field(default_factory=EngineHealth)
    vision: EngineHealth = Field(default_factory=EngineHealth)

class ConfidenceScores(ImmutableBase):
    technical_confidence: float = 0.0
    structure_confidence: float = 0.0
    smc_confidence: float = 0.0
    indicator_confidence: float = 0.0
    overall_confidence: float = 0.0

class MarketStructureSchema(ImmutableBase):
    trend: str = "sideways"
    bos: List[Dict[str, Any]] = Field(default_factory=list)
    choch: List[Dict[str, Any]] = Field(default_factory=list)
    swing_highs: List[Dict[str, Any]] = Field(default_factory=list)
    swing_lows: List[Dict[str, Any]] = Field(default_factory=list)

class SMCSchema(ImmutableBase):
    order_blocks: List[Dict[str, Any]] = Field(default_factory=list)
    breaker_blocks: List[Dict[str, Any]] = Field(default_factory=list)
    fair_value_gaps: List[Dict[str, Any]] = Field(default_factory=list)
    liquidity: List[Dict[str, Any]] = Field(default_factory=list)

class IndicatorsSchema(ImmutableBase):
    ema: Dict[str, Optional[float]] = Field(default_factory=dict)
    sma: Dict[str, Optional[float]] = Field(default_factory=dict)
    rsi: Dict[str, Optional[float]] = Field(default_factory=dict)
    macd: Dict[str, Optional[float]] = Field(default_factory=dict)
    atr: Dict[str, Optional[float]] = Field(default_factory=dict)
    bollinger: Dict[str, Optional[float]] = Field(default_factory=dict)

class MultiTimeframeSchema(ImmutableBase):
    tf_1m: Dict[str, Any] = Field(default_factory=dict)
    tf_5m: Dict[str, Any] = Field(default_factory=dict)
    tf_15m: Dict[str, Any] = Field(default_factory=dict)

class DecisionSchema(ImmutableBase):
    signal: str = "NO TRADE"
    confidence: float = 0.0
    entry: Optional[float] = None
    stoploss: Optional[float] = None
    takeprofit: Optional[float] = None
    risk_reward: Optional[float] = None

class PerformanceSchema(ImmutableBase):
    latencies: Dict[str, float] = Field(default_factory=dict)
    fps: float = 0.0

class AIMemoryPrep(ImmutableBase):
    memory_reference: Optional[str] = None
    memory_tags: List[str] = Field(default_factory=list)
    context_embedding_placeholder: Optional[List[float]] = None

class AIFlags(ImmutableBase):
    errors: List[str] = Field(default_factory=list)

class AIContext(ImmutableBase):
    metadata: MetadataSchema = Field(default_factory=MetadataSchema)
    readiness: ReadinessFlags = Field(default_factory=ReadinessFlags)
    image_references: ImageReferences = Field(default_factory=ImageReferences)
    current_candle: CandleSchema = Field(default_factory=CandleSchema)
    historical_context: HistoricalContext = Field(default_factory=HistoricalContext)
    engine_summary: EngineSummary = Field(default_factory=EngineSummary)
    confidence_scores: ConfidenceScores = Field(default_factory=ConfidenceScores)
    market_structure: MarketStructureSchema = Field(default_factory=MarketStructureSchema)
    smc: SMCSchema = Field(default_factory=SMCSchema)
    indicators: IndicatorsSchema = Field(default_factory=IndicatorsSchema)
    multi_timeframe: MultiTimeframeSchema = Field(default_factory=MultiTimeframeSchema)
    decision: DecisionSchema = Field(default_factory=DecisionSchema)
    performance: PerformanceSchema = Field(default_factory=PerformanceSchema)
    memory_prep: AIMemoryPrep = Field(default_factory=AIMemoryPrep)
    ai_flags: AIFlags = Field(default_factory=AIFlags)
