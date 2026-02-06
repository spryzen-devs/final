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
    
    # Rebuild RegionResults with new aid and recalculate fairness scores
    before_fairness = report.overall_fairness
    new_results = []
    new_education_fairness_list = []
    for r in results:
        na = new_aid.get(r.region_id, r.aid)
        new_aid_per_student = na / r.population if r.population > 0 else 0
        need_safe = r.education_need or 0.001
        ef = new_aid_per_student / need_safe
        new_education_fairness_list.append(ef)
        new_results.append((r, ef))
    
    # Re-normalize education_fairness to 0-100 scale for "after" fairness score
    ef_arr = np.array(new_education_fairness_list)
    ef_min, ef_max = ef_arr.min(), ef_arr.max()
    if ef_max > ef_min:
        new_fairness_scores = ((ef_arr - ef_min) / (ef_max - ef_min)) * 100
    else:
        new_fairness_scores = np.full(len(ef_arr), 50.0)
    
    # Build final RegionResults with proper new fairness scores
    final_new_results = []
    for (r, ef), new_fs in zip(new_results, new_fairness_scores):
        na = new_aid.get(r.region_id, r.aid)
        new_aid_per_student = na / r.population if r.population > 0 else 0
        final_new_results.append(RegionResult(
            region_id=r.region_id,
            region_name=r.region_name,
            population=r.population,
            aid=na,
            aid_per_student=new_aid_per_student,
            education_need=r.education_need,
            education_fairness=float(ef),
            fairness_score=float(new_fs),
            data_confidence=r.data_confidence,
            is_left_out=r.education_need > 0.5 and float(new_fs) < 40,
            ideal_aid=r.ideal_aid,
            aid_gap=r.ideal_aid - na if r.ideal_aid else None,
        ))
    
    new_overall = float(np.mean(new_fairness_scores))
    # Use RAW aid/need ratio for worst deficit region - shows real improvement (not min-max normalized)
    worst_deficit_before = min(r.education_fairness for r in deficit_regions)
    deficit_ids = {r.region_id for r in deficit_regions}
    worst_deficit_after = min(r.education_fairness for r in final_new_results if r.region_id in deficit_ids)
    raw_improvement = worst_deficit_after - worst_deficit_before
    raw_pct = (raw_improvement / worst_deficit_before * 100) if worst_deficit_before > 0 else 0

    return FairnessReport(
        region_results=final_new_results,
        total_budget=report.total_budget,
        overall_fairness=new_overall,
        left_out_regions=[r for r in final_new_results if r.is_left_out],
        before_after={
            "before": before_fairness,
            "after": new_overall,
            "worst_aid_per_need_before": worst_deficit_before,
            "worst_aid_per_need_after": worst_deficit_after,
            "raw_improvement": raw_improvement,
            "raw_pct_improvement": round(raw_pct, 1),
        },
    ), {
        "reallocated_amount": round(to_reduce, 2),
        "surplus_regions": len(surplus_regions),
        "deficit_regions": len(deficit_regions),
        "worst_aid_per_need_before": round(worst_deficit_before, 2),
        "worst_aid_per_need_after": round(worst_deficit_after, 2),
        "raw_improvement": round(raw_improvement, 2),
        "raw_pct_improvement": round(raw_pct, 1),
    }
