"""Streamlit web app for the Employee Burnout & Work-Life Balance Analytics project.

Important note: uses a public CC BY 4.0 survey dataset of Spanish university employees
(not IT professionals and not the project author's own survey).
Run on Windows: streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analyse import (
    SCALE_INFO,
    compare_groups,
    generate_key_findings,
    get_correlation_matrix,
    get_summary_stats,
    run_simple_regression,
)
from src.clean import CLEAN_DATA_PATH, run_cleaning

# Nice display labels for the real grouping columns in the dataset
GROUP_OPTIONS = {
    "Job Type": "job_type",
    "Contract Status": "contract_status",
    "Seniority": "seniority_group",
    "Sex": "sex",
}

REGRESSION_X_OPTIONS = {
    "Perceived Stress": "perceived_stress_score",
    "Technostress": "technostress_score",
    "Workload Fit": "workload_fit_score",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    """Load the cleaned CSV (and build it automatically if it does not exist yet)."""
    if not CLEAN_DATA_PATH.exists():
        cleaned_df, _ = run_cleaning()
        return cleaned_df
    return pd.read_csv(CLEAN_DATA_PATH)


def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    """Add sidebar filters for real columns and return the filtered DataFrame."""
    st.sidebar.header("Filter Survey Responses")

    job_types = sorted(df["job_type"].unique())
    selected_jobs = st.sidebar.multiselect("Job Type", job_types, default=job_types)

    contracts = sorted(df["contract_status"].unique())
    selected_contracts = st.sidebar.multiselect("Contract Status", contracts, default=contracts)

    seniority = sorted(df["seniority_group"].unique())
    selected_seniority = st.sidebar.multiselect("Seniority", seniority, default=seniority)

    sexes = sorted(df["sex"].unique())
    selected_sexes = st.sidebar.multiselect("Sex", sexes, default=sexes)

    min_age, max_age = int(df["age"].min()), int(df["age"].max())
    age_range = st.sidebar.slider("Age Range", min_age, max_age, (min_age, max_age))

    mask = (
        df["job_type"].isin(selected_jobs)
        & df["contract_status"].isin(selected_contracts)
        & df["seniority_group"].isin(selected_seniority)
        & df["sex"].isin(selected_sexes)
        & df["age"].between(age_range[0], age_range[1])
    )
    return df[mask].copy()


def show_metrics(df: pd.DataFrame) -> None:
    """Display 4 short headline metrics so labels never get cut off."""
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Respondents", len(df))
    pct_high = df["burnout_high_flag"].mean() * 100
    col2.metric(
        "High Burnout (%)",
        f"{pct_high:.1f}%",
        help="Share who scored high on burnout measures (survey threshold, not a medical diagnosis).",
    )
    col3.metric("Avg Stress (0-40)", f"{df['perceived_stress_score'].mean():.1f}")
    col4.metric("Avg Technostress", f"{df['technostress_score'].mean():.2f}")


def show_scale_guide() -> None:
    """Show a one-line plain-English guide for each scale and its direction."""
    with st.expander("What each scale means (plain English)"):
        rows = [
            {
                "Scale": info["label"],
                "What it measures": info["description"],
                "Direction": info["direction"],
            }
            for info in SCALE_INFO.values()
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption(
            "**Verified** against Asensio-Martínez et al. (2026): "
            "`sex`, `job_type`, `contract_status`, and `seniority_group` "
            "(Under 12 years vs. 12+ years; matches the paper's 60.3% figure). "
            "**Assumed / unverified** (no codebook PDF on Zenodo): "
            "exact year boundaries for raw `Antigüedad` sub-codes 1–4, "
            "`workload_fit_score` direction, and `burnout_high_flag` cutoff wording."
        )


def show_charts(df: pd.DataFrame) -> None:
    """Render 5 interactive Plotly charts adapted to the real dataset columns."""
    st.subheader("1. Distributions & Group Comparisons")

    group_label = st.selectbox("Group charts by:", list(GROUP_OPTIONS.keys()))
    group_col = GROUP_OPTIONS[group_label]

    left_col, right_col = st.columns(2)

    # Chart 1: Histogram of burnout exhaustion scores
    with left_col:
        hist_df = df.copy()
        hist_df["Burnout Measure Group"] = hist_df["burnout_high_flag"].map(
            {0: "Did not score high", 1: "Scored high on burnout measures"}
        )
        fig1 = px.histogram(
            hist_df,
            x="burnout_exhaustion",
            color="Burnout Measure Group",
            nbins=20,
            barmode="overlay",
            title="Burnout Exhaustion Distribution",
            labels={"burnout_exhaustion": "Exhaustion Score (0-6)"},
            color_discrete_map={
                "Did not score high": "#4C78A8",
                "Scored high on burnout measures": "#E45756",
            },
        )
        st.plotly_chart(fig1, use_container_width=True)

    # Chart 2: Box plot of workload fit across the chosen group
    with right_col:
        fig2 = px.box(
            df,
            x=group_col,
            y="workload_fit_score",
            color=group_col,
            title=f"Workload Fit by {group_label}",
            labels={group_col: group_label, "workload_fit_score": "Workload Fit (3-15)"},
        )
        fig2.update_layout(showlegend=False)
        st.plotly_chart(fig2, use_container_width=True)

    # Chart 3: Grouped bar chart comparing average technostress & burnout exhaustion
    group_table = compare_groups(df, group_col)
    bar_long = group_table.melt(
        id_vars=[group_col],
        value_vars=["technostress_score", "burnout_exhaustion"],
        var_name="Measure",
        value_name="Average Score",
    )
    measure_names = {
        "technostress_score": "Technostress (0-6)",
        "burnout_exhaustion": "Burnout Exhaustion (0-6)",
    }
    bar_long["Measure"] = bar_long["Measure"].map(measure_names)
    fig3 = px.bar(
        bar_long,
        x=group_col,
        y="Average Score",
        color="Measure",
        barmode="group",
        title=f"Technostress & Exhaustion by {group_label}",
        labels={group_col: group_label},
    )
    st.plotly_chart(fig3, use_container_width=True)

    with st.expander(f"See full group comparison table ({group_label})"):
        st.dataframe(group_table, hide_index=True, use_container_width=True)

    st.subheader("2. Correlations & Simple Regression")
    corr_col, reg_col = st.columns(2)

    # Chart 4: Correlation heatmap across the key numeric scales
    with corr_col:
        corr_matrix = get_correlation_matrix(df)
        short_labels = {
            "technostress_score": "Technostress",
            "perceived_stress_score": "Perceived Stress",
            "burnout_exhaustion": "Exhaustion",
            "burnout_cynicism": "Cynicism",
            "distress_score": "Distress",
            "workload_fit_score": "Workload Fit",
            "resilience_score": "Resilience",
            "job_satisfaction_score": "Job Satisfaction",
        }
        display_corr = corr_matrix.rename(index=short_labels, columns=short_labels)
        fig4 = px.imshow(
            display_corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
            title="Scale Correlations (Pearson r)",
        )
        st.plotly_chart(fig4, use_container_width=True)

    # Chart 5: Scatter plot with simple linear regression line
    with reg_col:
        x_label = st.selectbox("Choose predictor (X-axis):", list(REGRESSION_X_OPTIONS.keys()))
        x_col = REGRESSION_X_OPTIONS[x_label]
        reg = run_simple_regression(df, x_col=x_col, y_col="burnout_exhaustion")

        fig5 = px.scatter(
            df,
            x=x_col,
            y="burnout_exhaustion",
            opacity=0.65,
            title=f"{x_label} vs. Exhaustion",
            labels={x_col: x_label, "burnout_exhaustion": "Burnout Exhaustion (0-6)"},
        )

        if "error" not in reg:
            x_vals = np.linspace(df[x_col].min(), df[x_col].max(), 50)
            y_vals = reg["intercept"] + reg["slope"] * x_vals
            fig5.add_trace(
                go.Scatter(x=x_vals, y=y_vals, mode="lines", name="Trendline", line=dict(color="red", width=3))
            )

        st.plotly_chart(fig5, use_container_width=True)

    # Beginner-friendly regression explanation right underneath the chart
    if "error" in reg:
        st.warning(reg["error"])
    else:
        st.info(f"**Regression in simple words:** {reg['explanation']}")


def show_findings_and_limitations(df: pd.DataFrame) -> None:
    """Display honest key findings, summary stats, and study limitations."""
    st.subheader("3. Key Findings (Based on Current Filters)")
    for finding in generate_key_findings(df):
        st.markdown(f"- {finding}")

    with st.expander("View summary statistics table"):
        st.dataframe(get_summary_stats(df), use_container_width=True)

    st.subheader("4. Honest Limitations")
    st.markdown(
        """
- **Who was surveyed:** This is a **public dataset of Spanish university employees** (University of Zaragoza), **not** IT professionals and **not** my own survey.
- **No remote/hybrid column:** The original file does not record remote, hybrid, or onsite status, and has no direct work-life balance score. Workload fit (`workload_fit_score`) is used where relevant instead.
- **One point in time (cross-sectional):** Everyone answered the survey once, so we cannot track changes over time.
- **Correlation is not causation:** Even when two scores move together strongly, this does not prove one causes the other.
- **Not a medical diagnosis:** All burnout and distress numbers come from self-reported survey scales. We say **"scored high on burnout measures"**, never "diagnosed" or "has burnout".
- **Source & Licence:** Asensio-Martínez et al. (2025/2026), Zenodo DOI [10.5281/zenodo.17662702](https://doi.org/10.5281/zenodo.17662702), licensed under **CC BY 4.0**.
        """
    )


def show_data_download(df: pd.DataFrame) -> None:
    """Preview the cleaned data (hiding employee_id) and provide a CSV download button."""
    st.subheader("5. Cleaned Data Preview & Download")
    preview_df = df.drop(columns=["employee_id"], errors="ignore").head(15)
    st.dataframe(preview_df, hide_index=True, use_container_width=True)
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download filtered cleaned CSV",
        data=csv_bytes,
        file_name="cleaned_employee_burnout_survey.csv",
        mime="text/csv",
    )


def main() -> None:
    """Run the Streamlit dashboard."""
    st.set_page_config(page_title="Employee Burnout & Work-Life Analytics", layout="wide")
    st.title("Employee Burnout and Work-Life Balance Analytics App")
    st.caption(
        "Portfolio project exploring technostress, perceived stress, burnout measures, distress, "
        "resilience, workload fit, and job satisfaction using a public CC BY 4.0 survey of Spanish "
        "university employees (not IT professionals and not my own survey)."
    )

    df = load_data()
    filtered_df = apply_filters(df)

    if filtered_df.empty:
        st.warning("No respondents match your current filters. Adjust the sidebar to see data.")
        return

    show_metrics(filtered_df)
    show_scale_guide()
    show_charts(filtered_df)
    show_findings_and_limitations(filtered_df)
    show_data_download(filtered_df)


if __name__ == "__main__":
    main()
