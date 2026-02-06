"""Improved aid allocation and reallocation with simple, transparent logic."""

import numpy as np
from app.config import MAX_REGION_LOSS_PCT, MAX_REALLOCATION_SURPLUS_PCT
from app.models import FairnessReport, RegionResult


def compute_ideal_allocation(report: FairnessReport) -> FairnessReport:
    """
    Compute ideal aid allocation based on need.
    
    This is already done in the new fairness calculation,
    so this function just ensures all fields are populated.
    """
    # Ideal aid and gaps are now calculated in compute_fairness
    # This function just returns the report as-is
    return report


def find_reallocation_candidates(
    report: FairnessReport,
    threshold_pct: float = 0.15
) -> tuple[list[RegionResult], list[RegionResult]]:
    """
    Identify regions that can give aid (donors) and regions that need aid (recipients).
    
    Simple logic suitable for educational purposes:
    - Donors: Getting >15% more aid than they need
    - Recipients: Getting <15% less aid than they need
    
    Args:
        report: Fairness report with ideal_aid calculated
        threshold_pct: Threshold for identifying imbalance (default 15%)
        
    Returns:
        (donors, recipients) lists of RegionResult objects
    """
    donors = []
    recipients = []
    
    for r in report.region_results:
        if not r.ideal_aid or r.ideal_aid <= 0:
            continue
        
        # Calculate how much over/under the region is
        ratio = r.aid / r.ideal_aid
        
        if ratio > (1 + threshold_pct):
            # Over-aided: has surplus
            surplus = r.aid - r.ideal_aid
            donors.append(r)
        
        elif ratio < (1 - threshold_pct):
            # Under-aided: has deficit  
            deficit = r.ideal_aid - r.aid
            recipients.append(r)
    
    # Sort donors by surplus (most surplus first)
    donors_sorted = sorted(donors, key=lambda x: x.aid - x.ideal_aid, reverse=True)
    
    # Sort recipients by deficit and need (most needy first)
    recipients_sorted = sorted(
        recipients,
        key=lambda x: (x.education_need, x.ideal_aid - x.aid),
        reverse=True
    )
    
    return donors_sorted, recipients_sorted


def conservative_reallocation(
    report: FairnessReport,
    surplus_pct: float = MAX_REALLOCATION_SURPLUS_PCT,
    max_loss_pct: float = MAX_REGION_LOSS_PCT,
) -> tuple[FairnessReport, dict]:
    """
    Perform conservative reallocation of aid from over-aided to under-aided regions.
    
    Rules (child-friendly):
    1. Only take from regions that have EXTRA help (>15% more than needed)
    2. Only take a small part of their extra (max 25% of total)
    3. No region loses more than 10% of what they currently get
    4. Give to regions that need MORE help, prioritizing those with highest need
    
    Returns:
        (new_report, summary_dict) with reallocated aid and statistics
    """
    # Find donors and recipients
    donors, recipients = find_reallocation_candidates(report)
    
    if not donors or not recipients:
        return report, {
            "reallocated_amount": 0,
            "num_donors": 0,
            "num_recipients": 0,
            "before_fairness": report.overall_fairness,
            "after_fairness": report.overall_fairness,
            "pct_improvement": 0.0,
            "message": "No reallocation needed. Aid is already well-distributed.",
            "donors": [],
            "recipients": []
        }
    
    # Calculate how much we can reallocate
    total_surplus = sum(max(0, r.aid - r.ideal_aid) for r in donors)
    reallocatable = total_surplus * surplus_pct  # Only use portion of surplus
    
    total_deficit = sum(max(0, r.ideal_aid - r.aid) for r in recipients)
    to_redistribute = min(reallocatable, total_deficit)
    
    # Track changes
    new_aid_amounts = {r.region_id: r.aid for r in report.region_results}
    donor_changes = []
    recipient_changes = []
    
    # Take from donors (proportionally, respecting max_loss limit)
    remaining_to_collect = to_redistribute
    collected = 0
    
    for donor in donors:
        if remaining_to_collect <= 0:
            break
        
        surplus = donor.aid - donor.ideal_aid
        max_can_take = min(
            surplus * surplus_pct,  # Only take portion of surplus
            donor.aid * max_loss_pct,  # Don't take more than max% of current
            remaining_to_collect  # Don't take more than we need
        )
        
        if max_can_take > 0:
            new_aid_amounts[donor.region_id] = donor.aid - max_can_take
            collected += max_can_take
            remaining_to_collect -= max_can_take
            
            donor_changes.append({
                "region": donor.region_name,
                "before": round(donor.aid, 2),
                "after": round(new_aid_amounts[donor.region_id], 2),
                "gave": round(max_can_take, 2)
            })
    
    # Give to recipients (proportionally by need)
    total_recipient_need = sum(r.education_need for r in recipients)
    
    if total_recipient_need > 0:
        for recipient in recipients:
            # Share based on education need
            share_ratio = recipient.education_need / total_recipient_need
            amount_to_receive = collected * share_ratio
            
            new_aid_amounts[recipient.region_id] = recipient.aid + amount_to_receive
            
            recipient_changes.append({
                "region": recipient.region_name,
                "before": round(recipient.aid, 2),
                "after": round(new_aid_amounts[recipient.region_id], 2),
                "received": round(amount_to_receive, 2)
            })
    
    # Rebuild region results with new aid amounts
    new_results = []
    new_fairness_scores = []
    
    for r in report.region_results:
        new_aid = new_aid_amounts.get(r.region_id, r.aid)
        new_aid_per_student = new_aid / r.population if r.population > 0 else 0
        
        # Recalculate fairness score with new aid
        from src.fairness import compute_simple_fairness_score
        new_fs = compute_simple_fairness_score(new_aid, r.ideal_aid)
        new_fairness_scores.append(new_fs)
        
        # Recalculate education fairness
        need_safe = max(r.education_need, 0.001)
        new_ef = new_aid_per_student / need_safe
        
        # New aid gap
        new_gap = r.ideal_aid - new_aid if r.ideal_aid else None
        
        new_results.append(RegionResult(
            region_id=r.region_id,
            region_name=r.region_name,
            population=r.population,
            aid=new_aid,
            aid_per_student=new_aid_per_student,
            education_need=r.education_need,
            education_fairness=new_ef,
            fairness_score=new_fs,
            data_confidence=r.data_confidence,
            is_left_out=r.is_left_out,  # Status not changed by reallocation
            ideal_aid=r.ideal_aid,
            aid_gap=new_gap,
        ))
    
    # Calculate new overall fairness
    before_fairness = report.overall_fairness
    after_fairness = float(np.mean(new_fairness_scores)) if new_fairness_scores else before_fairness
    
    improvement = after_fairness - before_fairness
    pct_improvement = (improvement / before_fairness * 100) if before_fairness > 0 else 0
    
    # Create new report
    new_report = FairnessReport(
        region_results=new_results,
        total_budget=report.total_budget,  # Total budget unchanged
        overall_fairness=after_fairness,
        left_out_regions=[r for r in new_results if r.is_left_out],
        before_after={
            "before": before_fairness,
            "after": after_fairness,
            "improvement": improvement,
            "pct_improvement": pct_improvement
        }
    )
    
    # Summary for UI
    summary = {
        "reallocated_amount": round(collected, 2),
        "num_donors": len(donor_changes),
        "num_recipients": len(recipient_changes),
        "before_fairness": round(before_fairness, 1),
        "after_fairness": round(after_fairness, 1),
        "improvement": round(improvement, 1),
        "pct_improvement": round(pct_improvement, 1),
        "message": f"Moved ₹{collected:,.0f} from {len(donor_changes)} state(s) with extra help to {len(recipient_changes)} state(s) that need more. Fairness improved by {improvement:.1f} points!",
        "donors": donor_changes,
        "recipients": recipient_changes
    }
    
    return new_report, summary
