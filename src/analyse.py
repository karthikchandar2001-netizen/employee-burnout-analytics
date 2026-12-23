"""Analyse the cleaned employee burnout and psychosocial health survey.

Provides simple, interview-friendly functions for:
- summary statistics
- correlations (stress vs. burnout, workload fit, resilience, job satisfaction)
- group comparisons (job type, contract status, seniority, sex)
- simple linear regression with a plain-English R-squared explanation
"""

from pathlib import Path
import pandas as pd
from scipy import stats

CLEAN_DATA_PATH = Path("data/cleaned_survey.csv")

# One-line plain-English guide to every scale, including which direction is better/worse
SCALE_INFO = {
    "technostress_score": {
        "label": "Technostress (0-6)",
        "description": "Stress caused by using work technology (fatigue, anxiety, skepticism, low confidence).",
        "direction": "Higher = worse",
    },
    "perceived_stress_score": {
        "label": "Perceived Stress - PSS-10 (0-40)",
        "description": "How unpredictable, overloaded, or hard to control life felt recently.",
        "direction": "Higher = worse",
    },
    "burnout_exhaustion": {
        "label": "Burnout: Exhaustion - MBI-GS (0-6)",
        "description": "Feeling emotionally drained and worn out by work.",
        "direction": "Higher = worse",
    },
    "burnout_cynicism": {
        "label": "Burnout: Cynicism - MBI-GS (0-6)",
        "description": "Feeling detached, indifferent, or negative toward work.",
        "direction": "Higher = worse",
    },
    "distress_score": {
        "label": "Psychological Distress - GHQ-12 (0-36)",
        "description": "Short-term emotional strain and general mental well-being issues.",
        "direction": "Higher = worse",
    },
    "workload_fit_score": {
        "label": "Workload Fit - AWLS (3-15)",
        "description": "How manageable the workload feels (assumed direction from AWS convention & negative link to exhaustion).",
        "direction": "Higher = better",
    },
    "resilience_score": {
        "label": "Resilience - CD-RISC-10 (0-40)",
        "description": "Ability to bounce back and stay steady during stressful moments.",
        "direction": "Higher = better",
    },
    "job_satisfaction_score": {
        "label": "Job Satisfaction - SL (15-105)",
        "description": "Overall satisfaction with pay, work conditions, autonomy, and meaning.",
        "direction": "Higher = better",
    },
}

KEY_NUMERIC_COLS = list(SCALE_INFO.keys())


def load_cleaned_data(path: Path = CLEAN_DATA_PATH) -> pd.DataFrame:
    """Load the cleaned CSV created by src/clean.py."""
    return pd.read_csv(path)


def get_summary_stats(df: pd.DataFrame, cols: list[str] | None = None) -> pd.DataFrame:
    """Return count, mean, median, std, min, and max for the chosen numeric columns."""
    target_cols = cols or KEY_NUMERIC_COLS
    summary = df[target_cols].agg(["count", "mean", "median", "std", "min", "max"]).T
    summary = summary.round(2)
    summary.index = [SCALE_INFO[c]["label"] if c in SCALE_INFO else c for c in summary.index]
    summary["direction"] = [SCALE_INFO[c]["direction"] if c in SCALE_INFO else "" for c in target_cols]
    return summary


def get_correlation_matrix(df: pd.DataFrame, cols: list[str] | None = None) -> pd.DataFrame:
    """Calculate the Pearson correlation matrix across the key numeric scales."""
    target_cols = cols or KEY_NUMERIC_COLS
    return df[target_cols].corr(method="pearson").round(2)


def _describe_correlation(r_value: float) -> str:
    """Turn a correlation number (-1 to +1) into a short plain-English label."""
    strength = abs(r_value)
    if strength >= 0.7:
        size = "strong"
    elif strength >= 0.4:
        size = "moderate"
    elif strength >= 0.2:
        size = "weak"
    else:
        size = "very weak"
    direction = "positive" if r_value >= 0 else "negative"
    return f"{size} {direction}"


def get_pairwise_correlation(df: pd.DataFrame, col_x: str, col_y: str) -> dict:
    """Compute Pearson correlation (r) and p-value between two numeric columns."""
    pair = df[[col_x, col_y]].dropna()
    if len(pair) < 3:
        return {"r": None, "p_value": None, "n": len(pair), "description": "not enough data"}

    r_value, p_value = stats.pearsonr(pair[col_x], pair[col_y])
    return {
        "r": round(float(r_value), 3),
        "p_value": float(p_value),
        "n": int(len(pair)),
        "description": _describe_correlation(float(r_value)),
    }


def compare_groups(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Compare average scores and high-burnout-measure rates across a real group column."""
    cols_to_average = [
        "technostress_score",
        "perceived_stress_score",
        "burnout_exhaustion",
        "distress_score",
        "workload_fit_score",
        "resilience_score",
        "job_satisfaction_score",
    ]
    grouped = df.groupby(group_col, observed=True)
    result = grouped[cols_to_average].mean().round(2)
    # Add respondent count and % who scored high on burnout measures
    result.insert(0, "count", grouped.size())
    result["pct_high_burnout_measure"] = (grouped["burnout_high_flag"].mean() * 100).round(1)
    return result.reset_index()


def run_simple_regression(
    df: pd.DataFrame,
    x_col: str = "perceived_stress_score",
    y_col: str = "burnout_exhaustion",
) -> dict:
    """Fit a straight-line (simple linear) regression predicting y_col from x_col."""
    pair = df[[x_col, y_col]].dropna()
    if len(pair) < 3 or pair[x_col].nunique() < 2:
        return {
            "x_col": x_col,
            "y_col": y_col,
            "n": len(pair),
            "error": "Not enough variation or rows to fit a regression line.",
        }

    fit = stats.linregress(pair[x_col], pair[y_col])
    r_squared = float(fit.rvalue ** 2)
    pct_explained = round(r_squared * 100, 1)

    x_label = SCALE_INFO.get(x_col, {}).get("label", x_col)
    y_label = SCALE_INFO.get(y_col, {}).get("label", y_col)

    # Plain-English explanation written for a beginner
    explanation = (
        f"For every 1-point increase in {x_label}, the predicted {y_label} changes by "
        f"{fit.slope:+.3f} points on average. "
        f"R-squared is {r_squared:.2f} ({pct_explained}%). Think of R-squared like a grade for how "
        f"closely a straight line tracks the dots: here, {x_label} alone accounts for about "
        f"{pct_explained}% of the ups and downs in {y_label}, while the other "
        f"{round(100 - pct_explained, 1)}% comes from other factors not in this single-variable line. "
        "Remember: this shows an association, not proof that one causes the other."
    )

    return {
        "x_col": x_col,
        "y_col": y_col,
        "n": int(len(pair)),
        "slope": round(float(fit.slope), 4),
        "intercept": round(float(fit.intercept), 4),
        "r_value": round(float(fit.rvalue), 3),
        "r_squared": round(r_squared, 3),
        "pct_explained": pct_explained,
        "p_value": float(fit.pvalue),
        "explanation": explanation,
    }


def generate_key_findings(df: pd.DataFrame) -> list[str]:
    """Build 4-5 honest, plain-English findings directly from the given DataFrame."""
    n = len(df)
    if n < 5:
        return ["Not enough matching rows for reliable findings. Try broadening the sidebar filters."]

    high_burnout_pct = df["burnout_high_flag"].mean() * 100
    corr_stress_exhaust = get_pairwise_correlation(df, "perceived_stress_score", "burnout_exhaustion")
    corr_tech_exhaust = get_pairwise_correlation(df, "technostress_score", "burnout_exhaustion")
    corr_fit_exhaust = get_pairwise_correlation(df, "workload_fit_score", "burnout_exhaustion")
    corr_res_stress = get_pairwise_correlation(df, "resilience_score", "perceived_stress_score")

    findings = [
        f"Across {n} respondents in this view, {high_burnout_pct:.1f}% scored high on burnout measures "
        "(this is a survey threshold, not a medical diagnosis).",
        f"Perceived stress shows a {corr_stress_exhaust['description']} correlation with burnout exhaustion "
        f"(r = {corr_stress_exhaust['r']}). Higher stress tends to go hand in hand with higher exhaustion.",
        f"Technostress shows a {corr_tech_exhaust['description']} correlation with burnout exhaustion "
        f"(r = {corr_tech_exhaust['r']}).",
        f"Workload fit correlates negatively with burnout exhaustion (r = {corr_fit_exhaust['r']}), "
        "meaning people who rate their workload as more manageable also tend to report less exhaustion.",
        f"Resilience shows a {corr_res_stress['description']} correlation with perceived stress "
        f"(r = {corr_res_stress['r']}). Important: correlation does not prove causation.",
    ]
    return findings


def print_analysis_report(df: pd.DataFrame) -> None:
    """Print a friendly text report when running src/analyse.py directly."""
    print("=== Summary Statistics ===")
    print(get_summary_stats(df).to_string())

    print("\n=== Group Comparison: Job Type ===")
    print(compare_groups(df, "job_type").to_string(index=False))

    print("\n=== Group Comparison: Contract Status ===")
    print(compare_groups(df, "contract_status").to_string(index=False))

    print("\n=== Simple Linear Regression (Stress -> Burnout Exhaustion) ===")
    reg = run_simple_regression(df, "perceived_stress_score", "burnout_exhaustion")
    print(reg["explanation"])

    print("\n=== Key Findings ===")
    for item in generate_key_findings(df):
        print(f"- {item}")


if __name__ == "__main__":
    data = load_cleaned_data()
    print_analysis_report(data)
