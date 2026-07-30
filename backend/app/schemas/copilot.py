from pydantic import BaseModel

from enum import Enum


class Priority(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"


class RecommendationCategory(str, Enum):
    INVENTORY = "Inventory"
    PROCUREMENT = "Procurement"
    WAREHOUSE = "Warehouse"
    COST = "Cost"
    RISK = "Risk"

# -----------------------------
# Executive Summary
# -----------------------------

class ExecutiveSummary(BaseModel):

    title: str

    summary: str


# -----------------------------
# AI Recommendation
# -----------------------------

class Recommendation(BaseModel):

    title: str

    description: str

    priority: Priority          # Critical | High | Medium | Low

    category: RecommendationCategory         # Inventory | Warehouse | Procurement | Cost | Risk

    recommendation: str

    expected_impact: str

    confidence: float


# -----------------------------
# Dashboard Insight
# -----------------------------

class Insight(BaseModel):

    title: str

    value: str

    description: str


# -----------------------------
# Final Copilot Response
# -----------------------------

class CopilotResponse(BaseModel):

    executive_summary: ExecutiveSummary

    critical_actions: list[Recommendation]

    opportunities: list[Recommendation]

    cost_saving: list[Recommendation]

    insights: list[Insight]