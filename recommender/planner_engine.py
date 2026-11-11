"""
planner_engine.py
Hybrid Course Recommender Engine, Constraint Solver, and 4-Semester Study Plan Validator
for MS DSSB at Constructor University.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Tuple, Optional
from itertools import permutations
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from curriculum_data import (
    Module,
    FIXED_AND_CAREER_MODULES,
    ELECTIVE_MODULES,
    ALL_MODULES,
    REPLACEABLE_CAREER_MODULES,
)


@dataclass
class StudentProfile:
    background: str
    calc_linalg_rating: int  # 1 to 5
    prob_stats_rating: int   # 1 to 5
    prog_rating: int         # 1 to 5
    preferred_track: str     # "Society and Business", "Advanced Data Science", "Environment and Health", "Custom / Interdisciplinary Mix"
    interests_text: str
    assessment_pref: str     # "No Preference", "Prefer Project Reports & Term Papers", "Prefer Written Exams & Coding", "Prefer Presentations"
    do_internship: bool
    kept_career_module: str = "MDSSB-LAW-01"  # Relevant only  do_internship == True


@dataclass
class ElectiveRecommendation:
    module: Module
    total_score: float
    match_percentage: int
    semantic_score: float
    track_bonus: float
    remedial_bonus: float
    background_bonus: float
    assessment_bonus: float
    reasons: List[str] = field(default_factory=list)


@dataclass
class StudyPlanResult:
    semester_modules: Dict[int, List[Module]]  # {1: [...], 2: [...], 3: [...], 4: [...]}
    selected_electives: Dict[int, str]         # {1: code, 2: code, 3: code}
    semester_ects: Dict[int, float]
    area_ects: Dict[str, float]
    total_ects: float
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    auto_adjustments: List[str]


# ==============================================================================
# 1. HYBRID COURSE RECOMMENDER ENGINE
# ==============================================================================

BACKGROUND_DOMAIN_BOOSTS: Dict[str, Dict[str, float]] = {
    "Social Sciences (Sociology, Politics, Media)": {
        "MDSSB-SOCB-01": 8.0,
        "MDSSB-SOCB-02": 10.0,
        "MDSSB-ECON-01": 6.0,
        "MDE-CO-02": 5.0,
    },
    "Business & Economics": {
        "MDSSB-ECON-01": 10.0,
        "MSCM-CO-08": 8.0,
        "MDE-CO-02": 8.0,
        "MDE-BSC-01": 6.0,
    },
    "Computer Science, Math & Engineering": {
        "MDE-CO-04": 10.0,
        "MDE-BSC-01": 8.0,
        "MDE-CO-02": 8.0,
        "MDE-CO-07": 7.0,
    },
    "Natural, Environmental & Health Sciences": {
        "MDE-GEO-01": 10.0,
        "MDE-BIO-01": 10.0,
        "MDE-MET-05": 10.0,
        "MSCM-CO-08": 5.0,
    },
    "Humanities (History, Linguistics, Philosophy)": {
        "MDSSB-SOCB-01": 8.0,
        "MDSSB-SOCB-02": 7.0,
        "MDSSB-ECON-01": 6.0,
    },
}


def recommend_electives(profile: StudentProfile) -> List[ElectiveRecommendation]:
    """
    Scores all 14 Elective & Remedial modules using TF-IDF Cosine Similarity +
    Rule-based Track, Remedial, Background, and Assessment weights.
    """
    elective_list = list(ELECTIVE_MODULES.values())

    # 1. Build Corpus for TF-IDF Semantic Scoring
    corpus = [
        f"{m.title} {m.track} {m.keywords} {m.description}"
        for m in elective_list
    ]
    query_text = profile.interests_text.strip()

    if query_text:
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        tfidf_matrix = vectorizer.fit_transform(corpus + [query_text])
        cosine_sims = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1]).flatten()
        # Normalize semantic score to 0 - 45 points
        max_sim = float(np.max(cosine_sims)) if np.max(cosine_sims) > 0 else 1.0
        semantic_scores = (cosine_sims / max_sim) * 35.0 + (cosine_sims * 10.0)
    else:
        semantic_scores = np.full(len(elective_list), 15.0)

    recommendations: List[ElectiveRecommendation] = []

    for idx, mod in enumerate(elective_list):
        reasons: List[str] = []
        sem_score = float(semantic_scores[idx])
        if query_text and sem_score >= 18.0:
            reasons.append(f"High semantic match with your career & topic interests ({sem_score:.0f} pts)")

        # 2. Track Alignment Bonus (0 - 25 pts)
        track_bonus = 0.0
        if profile.preferred_track != "Custom / Interdisciplinary Mix":
            if mod.track == profile.preferred_track:
                track_bonus = 25.0
                reasons.append(f"Core elective in your chosen '{profile.preferred_track}' track (+25 pts)")
        else:
            if mod.track != "Remedial":
                track_bonus = 10.0

        # 3. Remedial & Skill Gap Logic
        remedial_bonus = 0.0
        if mod.code == "MDE-MET-01":
            if profile.calc_linalg_rating <= 2:
                remedial_bonus = 55.0
                reasons.append(
                    f"Strongly recommended: Your Calculus/Linear Algebra rating ({profile.calc_linalg_rating}/5) "
                    "indicates this Semester 1 refresher will be vital for Core Data Science modules (+55 pts)"
                )
            elif profile.calc_linalg_rating == 3:
                remedial_bonus = 10.0
                reasons.append("Helpful math refresher for moderate Calculus/Linear Algebra background (+10 pts)")
            else:
                remedial_bonus = -30.0  # Penalize remedial if student is already strong in math

        elif mod.code == "MDE-MET-02":
            if profile.prob_stats_rating <= 2:
                remedial_bonus = 55.0
                reasons.append(
                    f"Strongly recommended: Your Probability/Stats rating ({profile.prob_stats_rating}/5) "
                    "indicates this Semester 1 refresher is needed before advanced modeling (+55 pts)"
                )
            elif profile.prob_stats_rating == 3:
                remedial_bonus = 10.0
                reasons.append("Helpful statistics refresher for moderate Probability background (+10 pts)")
            else:
                remedial_bonus = -30.0

        # Programming boost for Python Data Engineering
        if mod.code == "MDE-CO-08" and profile.prog_rating in [2, 3]:
            remedial_bonus += 10.0
            reasons.append("Strengthens hands-on Python & Pandas engineering skills (+10 pts)")

        # 4. Academic Background Synergy Bonus (0 - 10 pts)
        bg_map = BACKGROUND_DOMAIN_BOOSTS.get(profile.background, {})
        background_bonus = bg_map.get(mod.code, 0.0)
        if background_bonus > 0:
            reasons.append(f"Complements your {profile.background} background (+{background_bonus:.0f} pts)")

        # 5. Assessment Preference Bonus (0 - 12 pts)
        assessment_bonus = 0.0
        if profile.assessment_pref == "Prefer Project Reports & Term Papers":
            if mod.assessment_category in ["Project Report", "Term Paper"]:
                assessment_bonus = 12.0
                reasons.append(f"Matches your preference for {mod.assessment_category}s (+12 pts)")
        elif profile.assessment_pref == "Prefer Written Exams & Coding":
            if mod.assessment_category in ["Written Exam", "Mixed (Exam + Code/Report)"]:
                assessment_bonus = 12.0
                reasons.append(f"Matches your preference for {mod.assessment_category}s (+12 pts)")
        elif profile.assessment_pref == "Prefer Presentations":
            if "Presentation" in mod.assessment or mod.assessment_category == "Presentation/Poster":
                assessment_bonus = 12.0
                reasons.append("Includes a major presentation component matching your preference (+12 pts)")

        total_raw = sem_score + track_bonus + remedial_bonus + background_bonus + assessment_bonus
        match_pct = int(np.clip(round(total_raw), 12, 99))

        if not reasons:
            reasons.append(f"Provides interdisciplinary breadth in {mod.track} ({mod.assessment})")

        recommendations.append(
            ElectiveRecommendation(
                module=mod,
                total_score=round(total_raw, 2),
                match_percentage=match_pct,
                semantic_score=round(sem_score, 1),
                track_bonus=track_bonus,
                remedial_bonus=remedial_bonus,
                background_bonus=background_bonus,
                assessment_bonus=assessment_bonus,
                reasons=reasons,
            )
        )

    # Sort descending by total_score
    recommendations.sort(key=lambda r: r.total_score, reverse=True)
    return recommendations


# ==============================================================================
# 2. AUTOMATED CONSTRAINT-AWARE 3-SEMESTER ELECTIVE SOLVER
# ==============================================================================

def auto_assign_electives(
    recommendations: List[ElectiveRecommendation],
) -> Tuple[Dict[int, str], List[str]]:
    """
    Finds the highest-scoring valid combination of 3 distinct Elective modules
    assigned to Semesters 1, 2, and 3 that satisfies:
      1. Semester availability (e.g., Sem 1, Sem 2, Sem 3)
      2. Hard Prerequisite: MDE-BSC-01 (Data Mining, Sem 2) requires MDE-CO-02 (Data Analytics, Sem 1)
      3. Co-requisite preference: MDE-MET-05 (Network Approaches) prefers MDE-GEO-01 (Geoinformatics)
    """
    score_map = {r.module.code: r.total_score for r in recommendations}
    all_codes = list(ELECTIVE_MODULES.keys())

    best_combo: Optional[Tuple[str, str, str]] = None
    best_combo_score = -1e9
    best_notes: List[str] = []

    # Evaluate all 3-permutations (m1 for Sem 1, m2 for Sem 2, m3 for Sem 3)
    for m1, m2, m3 in permutations(all_codes, 3):
        mod1 = ELECTIVE_MODULES[m1]
        mod2 = ELECTIVE_MODULES[m2]
        mod3 = ELECTIVE_MODULES[m3]

        # Check semester availability
        if 1 not in mod1.semesters:
            continue
        if 2 not in mod2.semesters:
            continue
        if 3 not in mod3.semesters:
            continue

        # Hard Prerequisite Rule: Data Mining (MDE-BSC-01) in Sem 2 requires Data Analytics (MDE-CO-02) in Sem 1
        if m2 == "MDE-BSC-01" and m1 != "MDE-CO-02":
            continue

        # Calculate combination score
        combo_score = score_map[m1] + score_map[m2] + score_map[m3]
        notes: List[str] = []

        if m2 == "MDE-BSC-01" and m1 == "MDE-CO-02":
            combo_score += 8.0  # Synergy bonus for completing Analytics -> Mining sequence
            notes.append(
                "Prerequisite Rule Applied: Scheduled 'MDE-CO-02 (Data Analytics)' in Semester 1 "
                "to unlock 'MDE-BSC-01 (Data Mining)' in Semester 2."
            )

        # Co-requisite Rule: Network Approaches in Biology (MDE-MET-05) requires Geoinformatics (MDE-GEO-01)
        chosen_set = {m1, m2, m3}
        if "MDE-MET-05" in chosen_set:
            if "MDE-GEO-01" not in chosen_set:
                combo_score -= 50.0  # Heavy penalty if co-requisite is missing
            else:
                # Ensure MDE-GEO-01 is taken before or alongside MDE-MET-05
                semester_of = {m1: 1, m2: 2, m3: 3}
                if semester_of["MDE-GEO-01"] <= semester_of["MDE-MET-05"]:
                    combo_score += 6.0
                    notes.append(
                        "Co-requisite Rule Applied: Co-scheduled 'MDE-GEO-01 (Geoinformatics)' "
                        "to satisfy 'MDE-MET-05 (Network Approaches in Biology and Medicine)'."
                    )
                else:
                    combo_score -= 25.0

        if combo_score > best_combo_score:
            best_combo_score = combo_score
            best_combo = (m1, m2, m3)
            best_notes = notes

    if best_combo is None:
        # Fallback default
        best_combo = ("MDSSB-SOCB-01", "MDSSB-SOCB-02", "MSCM-CO-08")

    return {1: best_combo[0], 2: best_combo[1], 3: best_combo[2]}, best_notes


# ==============================================================================
# 3. FULL 4-SEMESTER SCHEDULE BUILDER & CONSTRAINT VALIDATOR
# ==============================================================================

def build_and_validate_study_plan(
    profile: StudentProfile,
    selected_electives: Dict[int, str],
    auto_adjustments: Optional[List[str]] = None,
) -> StudyPlanResult:
    """
    Constructs the complete 4-semester study plan (Semesters 1-4) applying:
      - Path A (No Internship) vs. Path B (Internship Replacement Logic)
      - Elective placements for Semesters 1, 2, and 3
      - Real-time validation of Semester availability, Prerequisites, Co-requisites, and 120 ECTS balance.
    """
    errors: List[str] = []
    warnings: List[str] = []
    adjustments = list(auto_adjustments) if auto_adjustments else []

    sem_modules: Dict[int, List[Module]] = {1: [], 2: [], 3: [], 4: []}

    # --- 1. Populate Fixed Mandatory Modules ---
    # Semester 1 Fixed (25 ECTS)
    for code in ["MDSSB-DSOC-01", "MDSSB-DSOC-02", "MDSSB-MET-01", "MDSSB-APP-01", "MBA-NC-08", "CTLA-LANG-1"]:
        sem_modules[1].append(FIXED_AND_CAREER_MODULES[code])

    # Semester 2 Fixed Mandatory (22.5 ECTS)
    for code in ["MDSSB-DTRANS-01", "MDSSB-DTRANS-02", "MDSSB-MET-02", "MDSSB-DSCI-01", "CTLA-LANG-2"]:
        sem_modules[2].append(FIXED_AND_CAREER_MODULES[code])

    # Semester 3 Fixed Mandatory (15.0 ECTS)
    for code in ["MDSSB-DSAI-01", "MDSSB-DSAI-02", "MDSSB-MET-03"]:
        sem_modules[3].append(FIXED_AND_CAREER_MODULES[code])

    # Semester 4 Master Thesis (30.0 ECTS)
    sem_modules[4].append(FIXED_AND_CAREER_MODULES["MDSSB-THE-01"])

    # --- 2. Apply Internship Replacement Logic (*) ---
    if not profile.do_internship:
        # Path A (Without Internship): Capstone (Sem 3, 5 CP) + all three 2.5 CP Career Electives (Total = 12.5 CP)
        sem_modules[2].append(FIXED_AND_CAREER_MODULES["MDSSB-LAW-01"])
        sem_modules[3].append(FIXED_AND_CAREER_MODULES["MDSSB-CAP-01"])
        sem_modules[3].append(FIXED_AND_CAREER_MODULES["MDSSB-EIR-01"])
        sem_modules[3].append(FIXED_AND_CAREER_MODULES["CTLA-LANG-3"])
    else:
        # Path B (With Internship): Internship (Sem 3, 10 CP) replaces Capstone (5 CP) + TWO of the 2.5 CP Career Electives
        kept = profile.kept_career_module
        if kept not in REPLACEABLE_CAREER_MODULES:
            kept = "MDSSB-LAW-01"

        if kept == "MDSSB-LAW-01":
            sem_modules[2].append(FIXED_AND_CAREER_MODULES["MDSSB-LAW-01"])
            warnings.append(
                "Internship Path B Active: 'MDSSB-INT-01 (Internship, 10 ECTS)' in Sem 3 replaces "
                "'MDSSB-CAP-01 (Capstone)', 'MDSSB-EIR-01 (Ethics)', and 'CTLA-LANG-3 (Language III)'. "
                "Semester 2 and 3 loads remain balanced at 30.0 ECTS each."
            )
        elif kept in ["MDSSB-EIR-01", "CTLA-LANG-3"]:
            sem_modules[3].append(FIXED_AND_CAREER_MODULES[kept])
            warnings.append(
                f"Internship Path B Active: Keeping '{FIXED_AND_CAREER_MODULES[kept].title}' (2.5 ECTS in Sem 3) "
                "and replacing 'MDSSB-LAW-01 (IT Law, Sem 2)' shifts 2.5 ECTS from Semester 2 (27.5 ECTS) "
                "to Semester 3 (32.5 ECTS), while preserving the exact 120.0 ECTS degree total."
            )

        sem_modules[3].append(FIXED_AND_CAREER_MODULES["MDSSB-INT-01"])

    # --- 3. Place & Validate Electives across Semesters 1, 2, 3 ---
    chosen_elective_codes = [selected_electives[1], selected_electives[2], selected_electives[3]]

    # Check for duplicate electives
    if len(set(chosen_elective_codes)) < 3:
        errors.append(
            "Duplicate Elective Selected: You must select 3 distinct 5.0 ECTS Elective modules across Semesters 1, 2, and 3."
        )

    for sem in [1, 2, 3]:
        code = selected_electives[sem]
        if code not in ELECTIVE_MODULES:
            errors.append(f"Semester {sem}: Invalid elective module code '{code}'.")
            continue

        mod = ELECTIVE_MODULES[code]
        sem_modules[sem].append(mod)

        # Validate Semester Availability
        if sem not in mod.semesters:
            valid_str = ", ".join(f"Sem {s}" for s in mod.semesters)
            errors.append(
                f"Semester Availability Violation: '{mod.code} ({mod.title})' is scheduled in Semester {sem}, "
                f"but is ONLY offered in {valid_str}."
            )

        # Validate Hard Prerequisites
        for prereq in mod.prerequisites:
            # Must be taken in an earlier semester
            earlier_codes = [m.code for s in range(1, sem) for m in sem_modules[s]]
            if prereq not in earlier_codes:
                prereq_title = ALL_MODULES[prereq].title if prereq in ALL_MODULES else prereq
                errors.append(
                    f"Hard Prerequisite Violation: '{mod.code} ({mod.title})' in Semester {sem} "
                    f"strictly requires taking '{prereq} ({prereq_title})' in an earlier semester."
                )

        # Validate Co-requisites
        for coreq in mod.corequisites:
             current_or_earlier = [m.code for s in range(1, sem + 1) for m in sem_modules[s]]
             all_scheduled = [m.code for s in range(1, 5) for m in sem_modules[s]] + chosen_elective_codes
             if coreq not in current_or_earlier:
                 coreq_title = ALL_MODULES[coreq].title if coreq in ALL_MODULES else coreq
                 if coreq in all_scheduled:
                     warnings.append(
                         f"Co-requisite Order Notice: '{mod.code} ({mod.title})' in Semester {sem} has co-requisite "
                         f"'{coreq} ({coreq_title})', which is scheduled in a later semester."
                     )
                 else:
                     errors.append(
                         f"Co-requisite Violation: '{mod.code} ({mod.title})' in Semester {sem} requires "
                         f"'{coreq} ({coreq_title})' to be taken in the same or an earlier semester."
                     )

    # Check if student has low math/stats rating and skipped remedial modules
    if profile.calc_linalg_rating <= 2 and "MDE-MET-01" not in chosen_elective_codes:
        warnings.append(
            "Academic Advisory Notice: Your Calculus/Linear Algebra self-rating is <= 2/5, "
            "but 'MDE-MET-01 (Calculus and Linear Algebra for Graduate Students)' is not in your Semester 1 plan."
        )
    if profile.prob_stats_rating <= 2 and "MDE-MET-02" not in chosen_elective_codes:
        warnings.append(
            "Academic Advisory Notice: Your Probability/Statistics self-rating is <= 2/5, "
            "but 'MDE-MET-02 (Probabilities for Graduate Students)' is not in your Semester 1 plan."
        )

    # --- 4. Compute ECTS Totals by Semester and Area ---
    semester_ects: Dict[int, float] = {}
    area_ects: Dict[str, float] = {
        "Core": 0.0,
        "Methods": 0.0,
        "Discovery": 0.0,
        "Career": 0.0,
        "Elective": 0.0,
        "Master Thesis": 0.0,
    }

    for sem in [1, 2, 3, 4]:
        sem_sum = sum(m.ects for m in sem_modules[sem])
        semester_ects[sem] = sem_sum
        for m in sem_modules[sem]:
            area_ects[m.area] = area_ects.get(m.area, 0.0) + m.ects

    total_ects = sum(semester_ects.values())
    if abs(total_ects - 120.0) > 1e-5:
        errors.append(f"Total Degree ECTS Violation: Plan sums to {total_ects:.1f} ECTS instead of the mandatory 120.0 ECTS.")

    return StudyPlanResult(
        semester_modules=sem_modules,
        selected_electives=selected_electives,
        semester_ects=semester_ects,
        area_ects=area_ects,
        total_ects=total_ects,
        is_valid=(len(errors) == 0),
        errors=errors,
        warnings=warnings,
        auto_adjustments=adjustments,
    )


# ==============================================================================
# 4. EXPORT UTILITIES (DATAFRAME, CSV, MARKDOWN REPORT)
# ==============================================================================

def plan_to_dataframe(plan: StudyPlanResult) -> pd.DataFrame:
    """Converts the 4-semester StudyPlanResult into a clean Pandas DataFrame."""
    rows = []
    for sem in [1, 2, 3, 4]:
        for mod in plan.semester_modules[sem]:
            rows.append(
                {
                    "Semester": f"Semester {sem}",
                    "Code": mod.code,
                    "Module Title": mod.title,
                    "Area": mod.area if mod.area != "Elective" else f"Elective ({mod.track})",
                    "Status": "Mandatory (m)" if mod.status == "m" else "Mandatory Elective (me)",
                    "Assessment Type": mod.assessment,
                    "Category": mod.assessment_category,
                    "ECTS": mod.ects,
                }
            )
    return pd.DataFrame(rows)


def generate_markdown_report(profile: StudentProfile, plan: StudyPlanResult) -> str:
    """Generates a downloadable Markdown study plan report."""
    lines = [
        "# Constructor University — MSc DSSB Personalized Study Plan (Fall 2026)",
        "",
        "## 1. Student Profile Summary",
        f"- **Academic Background:** {profile.background}",
        f"- **Preferred Specialization Track:** {profile.preferred_track}",
        f"- **Self-Assessment (1-5):** Calculus/LinAlg: `{profile.calc_linalg_rating}/5` | Probability/Stats: `{profile.prob_stats_rating}/5` | Python/R: `{profile.prog_rating}/5`",
        f"- **Assessment Preference:** {profile.assessment_pref}",
        f"- **Internship Track:** {'Path B — 10 ECTS Internship (Keeping ' + profile.kept_career_module + ')' if profile.do_internship else 'Path A — Capstone Project + All 3 Career Electives'}",
        f"- **Validation Status:** {'VALID (Obeys all Fall 2026 Examination Regulations)' if plan.is_valid else 'INVALID (Contains Rule Violations)'}",
        "",
        "## 2. Semester-by-Semester Schedule (120 ECTS)",
    ]

    for sem in [1, 2, 3, 4]:
        lines.append(f"\n### Semester {sem} ({plan.semester_ects[sem]:.1f} ECTS)")
        lines.append("| Code | Module Title | Area | Status | Assessment | ECTS |")
        lines.append("| :--- | :--- | :--- | :---: | :--- | :---: |")
        for m in plan.semester_modules[sem]:
            area_label = m.area if m.area != "Elective" else f"Elective ({m.track})"
            lines.append(f"| `{m.code}` | {m.title} | {area_label} | `{m.status}` | {m.assessment} | {m.ects:.1f} |")

    lines.append("\n## 3. ECTS Summary by Curriculum Area")
    for area, ects in plan.area_ects.items():
        lines.append(f"- **{area}:** {ects:.1f} ECTS")
    lines.append(f"- **Total Degree Credits:** **{plan.total_ects:.1f} / 120.0 ECTS**")

    return "\n".join(lines)