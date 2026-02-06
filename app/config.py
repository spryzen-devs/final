"""Constants and conceptual roles for the Education Fair Aid system."""

from enum import Enum
from typing import FrozenSet

# Conceptual roles for schema-agnostic column mapping
class ConceptualRole(str, Enum):
    REGION = "REGION"
    POPULATION = "POPULATION"
    AID = "AID"
    POVERTY = "POVERTY"
    DROPOUT = "DROPOUT"
    LITERACY = "LITERACY"
    DISASTER = "DISASTER"


# Heuristic keywords for each conceptual role (lowercase for matching)
ROLE_KEYWORDS: dict[ConceptualRole, FrozenSet[str]] = {
    ConceptualRole.REGION: frozenset({
        "region", "district", "area", "zone", "location", "state", "province",
        "county", "block", "mandal", "taluk"
    }),
    ConceptualRole.POPULATION: frozenset({
        "population", "student", "enrollment", "enrolled", "count", "children",
        "pupil", "school_age"
    }),
    ConceptualRole.AID: frozenset({
        "aid", "fund", "grant", "allocation", "budget", "spending", "expenditure",
        "total_funds", "education_fund"
    }),
    ConceptualRole.POVERTY: frozenset({
        "poverty", "income", "deprivation", "socioeconomic", "deprived",
        "income_index", "economic"
    }),
    ConceptualRole.DROPOUT: frozenset({
        "dropout", "attrition", "completion", "retention", "risk"
    }),
    ConceptualRole.LITERACY: frozenset({
        "literacy", "outcome", "achievement", "performance", "pass", "graduation",
        "literacy_pct", "literacy_rate"
    }),
    ConceptualRole.DISASTER: frozenset({
        "disaster", "crisis", "emergency", "conflict", "severity"
    }),
}

# Education need score weights (transparent, adjustable)
NEED_WEIGHTS = {
    "poverty": 0.4,
    "dropout": 0.4,
    "literacy_deficit": 0.2,
}

# Reallocation constraints (balanced: meaningful impact, still conservative)
MAX_REALLOCATION_SURPLUS_PCT = 0.25   # Reallocate up to 25% of surplus
MAX_REGION_LOSS_PCT = 0.10            # No region loses more than 10%

# Fairness score bands (diagnostic only)
FAIRNESS_BANDS = {
    "critical": (0, 40),
    "needs_improvement": (40, 70),
    "fairly_supported": (70, 100),
}
