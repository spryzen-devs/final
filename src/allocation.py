"""Features 10-11: Ideal Allocation, Gap Analysis, Conservative Reallocation."""

import numpy as np

from app.config import MAX_REGION_LOSS_PCT, MAX_REALLOCATION_SURPLUS_PCT
from app.models import FairnessReport, RegionResult


def compute_ideal_allocation(report: FairnessReport) -> FairnessReport:
    """Compute ideal_aid and aid_gap for each region."""
    total_budget = report.total_budget
    total_need = sum(r.education_need for r in report.region_results)
    
    if total_need <= 0:
        return report
    
    results = []
    for r in report.region_results:
        ideal_aid = (r.education_need / total_need) * total_budget
        aid_gap = ideal_aid - r.aid
        results.append(RegionResult(
            region_id=r.region_id,
            region_name=r.region_name,
            population=r.population,
            aid=r.aid,
            aid_per_student=r.aid_per_student,
            education_need=r.education_need,
            education_fairness=r.education_fairness,
            fairness_score=r.fairness_score,
            data_confidence=r.data_confidence,
            is_left_out=r.is_left_out,
            ideal_aid=ideal_aid,
            aid_gap=aid_gap,
        ))
    
    return FairnessReport(
        region_results=results,
        total_budget=report.total_budget,
        overall_fairness=report.overall_fairness,
        left_out_regions=report.left_out_regions,
        before_after=report.before_after,
    )


def conservative_reallocation(
    report: FairnessReport,
    surplus_pct: float = MAX_REALLOCATION_SURPLUS_PCT,
    max_loss_pct: float = MAX_REGION_LOSS_PCT,
) -> tuple[FairnessReport, dict]:
    """
    Conservative reallocation: ≤ surplus_pct of surplus, no region loses more than max_loss_pct.
    Returns (new_report, summary_dict).
    """
    results = list(report.region_results)
    
    # Surplus regions (aid > ideal)
    surplus_regions = [r for r in results if r.ideal_aid and r.aid_gap and r.aid_gap < 0]
    deficit_regions = [r for r in results if r.ideal_aid and r.aid_gap and r.aid_gap > 0]
    
    if not surplus_regions or not deficit_regions:
        return report, {"message": "No reallocation needed or possible."}
    
    # Total surplus available (only surplus_pct of it)
    total_surplus = sum(-r.aid_gap for r in surplus_regions)
    reallocatable = total_surplus * surplus_pct
    
    # Total deficit
    total_deficit = sum(r.aid_gap for r in deficit_regions)
    to_reduce = min(reallocatable, total_deficit)
    
    # Build new aid amounts
    new_aid = {r.region_id: r.aid for r in results}
    
    # Reduce surplus regions (no more than max_loss_pct)
    remaining = to_reduce
    for r in surplus_regions:
        if remaining <= 0:
            break
        max_reduction = r.aid * max_loss_pct
        reduction = min(-r.aid_gap * surplus_pct, max_reduction, remaining)
        new_aid[r.region_id] = r.aid - reduction
        remaining -= reduction
    
    # Add to deficit regions proportionally by need
    need_deficit = sum(r.education_need for r in deficit_regions)
    if need_deficit > 0:
        for r in deficit_regions:
            share = r.education_need / need_deficit
            add = to_reduce * share
            new_aid[r.region_id] = r.aid + add
    
    # Rebuild RegionResults with new aid
    before_fairness = report.overall_fairness
    new_results = []
    for r in results:
        na = new_aid.get(r.region_id, r.aid)
        new_aid_per_student = na / r.population if r.population > 0 else 0
        need_safe = r.education_need or 0.001
        ef = new_aid_per_student / need_safe
        # Re-score (simplified - full rescore would need full pipeline)
        new_results.append(RegionResult(
            region_id=r.region_id,
            region_name=r.region_name,
            population=r.population,
            aid=na,
            aid_per_student=new_aid_per_student,
            education_need=r.education_need,
            education_fairness=ef,
            fairness_score=r.fairness_score,  # Keep for now; full rescore in UI
            data_confidence=r.data_confidence,
            is_left_out=r.is_left_out,
            ideal_aid=r.ideal_aid,
            aid_gap=r.ideal_aid - na if r.ideal_aid else None,
        ))
    
    new_overall = float(np.mean([r.fairness_score for r in new_results]))
    pct_improvement = ((new_overall - before_fairness) / before_fairness * 100) if before_fairness else 0
    
    return FairnessReport(
        region_results=new_results,
        total_budget=report.total_budget,
        overall_fairness=new_overall,
        left_out_regions=[r for r in new_results if r.is_left_out],
        before_after={"before": before_fairness, "after": new_overall, "pct_improvement": pct_improvement},
    ), {
        "reallocated_amount": to_reduce,
        "before_fairness": before_fairness,
        "after_fairness": new_overall,
        "pct_improvement": round(pct_improvement, 2),
        "message": f"Reallocated {to_reduce:.0f} units. Fairness improved by {pct_improvement:.1f}%.",
    }
