"""Feature 3: Semantic Mapping Layer - maps arbitrary columns to conceptual roles."""

from app.config import ConceptualRole, ROLE_KEYWORDS
from app.models import ParsedDataset, SemanticMapping


def map_columns_to_roles(parsed: ParsedDataset) -> dict[str, SemanticMapping]:
    """
    Map each column to a conceptual role using name heuristics and distribution inference.
    Returns mapping: role -> SemanticMapping (or column -> SemanticMapping for UI).
    """
    result: dict[str, SemanticMapping] = {}
    
    for col, meta in parsed.column_metadata.items():
        tokens = set(meta.tokens)
        best_role = None
        best_conf = 0.0
        
        for role, keywords in ROLE_KEYWORDS.items():
            overlap = len(tokens & keywords) / max(len(keywords), 1)
            # Also check full column name
            col_lower = col.lower()
            name_match = any(kw in col_lower for kw in keywords)
            if name_match:
                overlap = max(overlap, 0.6)
            
            # Distribution-based boost for numeric columns
            if meta.dtype == "numeric" and meta.mean is not None:
                if role == ConceptualRole.AID and meta.mean > 1000 and meta.max_val and meta.max_val > 10000:
                    overlap = max(overlap, 0.5)
                if role == ConceptualRole.POPULATION and 0 < meta.mean < 1e7:
                    overlap = max(overlap, 0.4)
            
            if overlap > best_conf:
                best_conf = overlap
                best_role = role
        
        if best_role and best_conf >= 0.2:
            result[col] = SemanticMapping(
                column=col,
                role=best_role.value,
                confidence=min(best_conf, 0.95),
                is_derived=False,
            )
    
    return result


def get_role_to_column(mappings: dict[str, SemanticMapping]) -> dict[str, str]:
    """Get best column for each role (for pipeline use)."""
    role_to_col: dict[str, str] = {}
    for col, m in mappings.items():
        if m.role not in role_to_col or m.confidence > mappings.get(role_to_col[m.role], SemanticMapping("", "", 0)).confidence:
            role_to_col[m.role] = col
    return role_to_col
