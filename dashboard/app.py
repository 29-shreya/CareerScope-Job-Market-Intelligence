import os
import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CareerScope | Job Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# 2. CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #080F1E, #101C33);
    color: #F8FAFC;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1550px;
}
[data-testid="stSidebar"] {
    background: #111C32;
    border-right: 1px solid #263B5A;
}
h1, h2, h3, h4 {
    color: #F8FAFC !important;
    font-weight: 700 !important;
}
p, label {
    color: #CBD5E1;
}
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #172B4D, #203F68);
    border: 1px solid #315782;
    border-radius: 15px;
    padding: 20px;
    box-shadow: 0 5px 18px rgba(0,0,0,0.2);
}
[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}
[data-testid="stMetricValue"] {
    color: #60A5FA !important;
    font-weight: 700;
}
.stTextInput input {
    background-color: #172B4D !important;
    color: white !important;
    border: 1px solid #315782 !important;
    border-radius: 9px !important;
}
[data-baseweb="select"] > div {
    background-color: #172B4D !important;
    color: white !important;
    border-color: #315782 !important;
}
[data-testid="stAlert"] {
    background-color: #172B4D !important;
    border: 1px solid #315782 !important;
    color: #FFFFFF !important;
    border-radius: 12px;
}
[data-testid="stDataFrame"] {
    border: 1px solid #315782;
    border-radius: 12px;
}
.stDownloadButton button {
    background: #2563EB;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 8px 18px;
}
.stDownloadButton button:hover {
    background: #1D4ED8;
    color: white;
}
hr {
    border-color: #263B5A !important;
}
</style>
""", unsafe_allow_html=True)

# =========================================================
# 3. DATABASE CONNECTION
# =========================================================

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )


@st.cache_data(ttl=10)
def load_data():
    conn = get_connection()
    try:
        skills = pd.read_sql(
            """
            SELECT *
            FROM skill_demand
            ORDER BY active_jobs DESC
            """,
            conn
        )

        salaries = pd.read_sql(
            """
            SELECT *
            FROM salary_statistics
            """,
            conn
        )

        return skills, salaries
    finally:
        conn.close()


# =========================================================
# 4. HELPER FUNCTIONS
# =========================================================

def style_chart(fig, height=430):
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Arial", color="#F8FAFC", size=13),
        margin=dict(l=90, r=30, t=55, b=65),
        legend=dict(font=dict(color="#F8FAFC"))
    )

    fig.update_xaxes(
        tickfont=dict(color="#CBD5E1"),
        title_font=dict(color="#FFFFFF"),
        gridcolor="#263B5A"
    )

    fig.update_yaxes(
        tickfont=dict(color="#CBD5E1"),
        title_font=dict(color="#FFFFFF"),
        gridcolor="#263B5A"
    )

    return fig


def make_download(df, filename, label):
    csv_data = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label=label,
        data=csv_data,
        file_name=filename,
        mime="text/csv"
    )


def highlight_card(label, value, description, accent):
    st.markdown(
        f"""
        <div style="
            background: linear-gradient(135deg, #172B4D, #203F68);
            padding: 25px;
            border-radius: 15px;
            border: 1px solid {accent};
            min-height: 155px;
        ">
            <p style="
                color:{accent};
                font-size:15px;
                font-weight:600;
                margin-bottom:12px;
            ">
                {label}
            </p>
            <h2 style="
                color:#FFFFFF;
                margin:5px 0;
            ">
                {value}
            </h2>
            <p style="
                color:#E2E8F0;
                font-size:15px;
            ">
                {description}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================================================
# 5. LOAD AND PREPARE DATA
# =========================================================

try:
    skills, salaries = load_data()

    if skills.empty or salaries.empty:
        st.warning("No data available in the database.")
        st.stop()

    numeric_skill_columns = [
        "active_jobs",
        "share_of_tech_jobs_pct"
    ]

    numeric_salary_columns = [
        "stated_salaries",
        "lower_quartile_lpa",
        "median_lpa",
        "upper_quartile_lpa"
    ]

    for col in numeric_skill_columns:
        skills[col] = pd.to_numeric(skills[col], errors="coerce")

    for col in numeric_salary_columns:
        salaries[col] = pd.to_numeric(salaries[col], errors="coerce")

    skills = skills.dropna(
        subset=["active_jobs", "share_of_tech_jobs_pct"]
    ).copy()

    salaries = salaries.dropna(subset=["median_lpa"]).copy()

    experience = salaries[
        salaries["group_type"].astype(str).str.strip().str.lower() == "experience"
    ].copy()

    role_salary = salaries[
        salaries["group_type"].astype(str).str.strip().str.lower() == "role_family"
    ].copy()

    skill_salary = salaries[
        salaries["group_type"].astype(str).str.strip().str.lower() == "skill"
    ].copy()

    skills["match_key"] = (
        skills["skill"].astype(str).str.strip().str.lower()
    )

    skill_salary["match_key"] = (
        skill_salary["group_name"].astype(str).str.strip().str.lower()
    )

    skill_comparison = pd.merge(
        skills,
        skill_salary,
        on="match_key",
        how="inner",
        suffixes=("_demand", "_salary")
    )

    # =====================================================
    # 6. SIDEBAR
    # =====================================================

    st.sidebar.title("📊 CareerScope")
    st.sidebar.caption("INDIA JOB MARKET INTELLIGENCE")
    st.sidebar.divider()

    page = st.sidebar.radio(
        "NAVIGATION",
        [
            "Overview",
            "Skills Analysis",
            "Salary Analysis",
            "Career Insights",
            "About Project"
        ]
    )

    st.sidebar.divider()
    st.sidebar.markdown("### 📌 Project Information")
    st.sidebar.write("🌍 Country: India")
    st.sidebar.write(f"💻 Skills Dataset: {len(skills)} records")
    st.sidebar.write(f"💰 Salary Dataset: {len(salaries)} records")
    st.sidebar.divider()
    st.sidebar.caption(
        "Built using Python, MySQL, Streamlit and Plotly."
    )

    # =====================================================
    # 7. OVERVIEW PAGE
    # =====================================================

    if page == "Overview":

        st.title("🇮🇳 CareerScope")
        st.caption("INDIA JOB MARKET INTELLIGENCE PLATFORM")
        st.write(
            "Explore technology skill demand and salary "
            "trends in India's technology market."
        )
        st.divider()

        st.subheader("📊 Market Overview")
        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Skills Analysed", len(skills))
        col2.metric("Salary Records", len(salaries))

        most_demanded = skills.loc[skills["active_jobs"].idxmax()]
        col3.metric("Highest Demand Skill", most_demanded["skill"])
        col4.metric(
            "Average Skill Demand",
            f"{skills['active_jobs'].mean():,.0f}"
        )

        st.divider()
        st.subheader("🔥 Technology Skills Insights")
        left, right = st.columns(2)

        with left:
            st.markdown("#### Top 10 In-Demand Skills")
            top_skills = skills.nlargest(10, "active_jobs")
            fig1 = px.bar(
                top_skills,
                x="active_jobs",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#3B82F6"],
                labels={
                    "active_jobs": "Active Jobs",
                    "skill": "Technology"
                }
            )
            fig1.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(
                style_chart(fig1),
                use_container_width=True
            )

        with right:
            st.markdown("#### Skills Demand Share")
            share_data = skills.nlargest(10, "share_of_tech_jobs_pct")
            fig2 = px.bar(
                share_data,
                x="share_of_tech_jobs_pct",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#06B6D4"],
                labels={
                    "share_of_tech_jobs_pct": "Job Share (%)",
                    "skill": "Technology"
                }
            )
            fig2.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(
                style_chart(fig2),
                use_container_width=True
            )

        st.divider()
        st.subheader("💰 Salary Insights")
        left, right = st.columns(2)

        with left:
            st.markdown("#### Salary by Experience")
            if not experience.empty:
                fig3 = px.line(
                    experience,
                    x="group_name",
                    y="median_lpa",
                    markers=True,
                    color_discrete_sequence=["#38BDF8"],
                    labels={
                        "group_name": "Experience",
                        "median_lpa": "Median Salary (LPA)"
                    }
                )
                fig3.update_traces(line_width=4, marker_size=10)
                st.plotly_chart(
                    style_chart(fig3),
                    use_container_width=True
                )
            else:
                st.info("Experience salary data unavailable.")

        with right:
            st.markdown("#### Salary by Role Family")
            if not role_salary.empty:
                fig4 = px.bar(
                    role_salary,
                    x="group_name",
                    y="median_lpa",
                    color_discrete_sequence=["#818CF8"],
                    labels={
                        "group_name": "Role Family",
                        "median_lpa": "Median Salary (LPA)"
                    }
                )
                fig4.update_layout(xaxis_tickangle=-30)
                st.plotly_chart(
                    style_chart(fig4),
                    use_container_width=True
                )
            else:
                st.info("Role-family salary data unavailable.")

        st.divider()

        # =================================================
        # 9. KEY MARKET HIGHLIGHTS
        # =================================================

        st.subheader("📌 Key Market Highlights")

        # Find the skill with the highest active-job demand.
        highest_skill = skills.loc[skills["active_jobs"].idxmax()]

        # Keep only experience-group rows with valid median salaries.
        experience_data = salaries[
            (
                salaries["group_type"]
                .astype(str)
                .str.strip()
                .str.lower() == "experience"
            )
            & salaries["median_lpa"].notna()
        ].copy()

        col1, col2 = st.columns(2)

        with col1:
            highlight_card(
                "🔥 MOST DEMANDED SKILL",
                str(highest_skill["skill"]),
                f"{highest_skill['active_jobs']:,.0f} active jobs",
                "#93C5FD"
            )

        with col2:
            if not experience_data.empty:
                highest_experience = experience_data.loc[
                    experience_data["median_lpa"].idxmax()
                ]

                highlight_card(
                    "💰 HIGHEST EXPERIENCE-GROUP MEDIAN",
                    f"₹{highest_experience['median_lpa']:.2f} LPA",
                    str(highest_experience["group_name"]),
                    "#67E8F9"
                )
            else:
                st.info("Experience salary data unavailable.")

        st.caption(
            "Source: Aggregated India technology job-market "
            "skills demand and salary statistics."
        )

    # =====================================================
    # 8. SKILLS ANALYSIS PAGE
    # =====================================================

    elif page == "Skills Analysis":

        st.title("💻 Skills Analysis")
        st.caption("Search, filter and compare technology skills.")
        st.divider()

        search = st.text_input(
            "🔍 Search Technology",
            placeholder="Search Python, SQL, AWS, Java..."
        )

        col1, col2 = st.columns(2)

        with col1:
            min_jobs = st.slider(
                "Minimum Active Jobs",
                min_value=0,
                max_value=max(1, int(skills["active_jobs"].max())),
                value=0,
                step=500
            )

        with col2:
            min_share = st.slider(
                "Minimum Job Share (%)",
                min_value=0.0,
                max_value=max(1.0, float(skills["share_of_tech_jobs_pct"].max())),
                value=0.0,
                step=1.0
            )

        filtered_skills = skills[
            (skills["active_jobs"] >= min_jobs)
            & (skills["share_of_tech_jobs_pct"] >= min_share)
        ].copy()

        if search:
            filtered_skills = filtered_skills[
                filtered_skills["skill"].str.contains(
                    search,
                    case=False,
                    na=False,
                    regex=False
                )
            ]

        col1, col2, col3 = st.columns(3)
        col1.metric("Matching Skills", len(filtered_skills))
        col2.metric(
            "Total Active Jobs",
            f"{filtered_skills['active_jobs'].sum():,.0f}"
        )

        average_share = (
            filtered_skills["share_of_tech_jobs_pct"].mean()
            if not filtered_skills.empty else 0
        )
        col3.metric("Average Job Share", f"{average_share:.2f}%")
        st.divider()

        if not filtered_skills.empty:
            st.subheader("📊 Skills Demand Ranking")
            fig = px.bar(
                filtered_skills.nlargest(15, "active_jobs"),
                x="active_jobs",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#3B82F6"],
                labels={
                    "active_jobs": "Active Jobs",
                    "skill": "Technology"
                }
            )
            fig.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(
                style_chart(fig, 500),
                use_container_width=True
            )

            st.subheader("🗂️ Technology Skills Treemap")
            fig_tree = px.treemap(
                filtered_skills,
                path=["skill"],
                values="active_jobs",
                color="share_of_tech_jobs_pct",
                color_continuous_scale="Blues"
            )
            st.plotly_chart(
                style_chart(fig_tree, 500),
                use_container_width=True
            )

            st.subheader("📈 Technology Job Share")
            fig_share = px.bar(
                filtered_skills.nlargest(15, "share_of_tech_jobs_pct"),
                x="share_of_tech_jobs_pct",
                y="skill",
                orientation="h",
                color_discrete_sequence=["#06B6D4"],
                labels={
                    "share_of_tech_jobs_pct": "Job Share (%)",
                    "skill": "Technology"
                }
            )
            fig_share.update_layout(yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(
                style_chart(fig_share, 500),
                use_container_width=True
            )

            st.subheader("📋 Skills Dataset")
            display_columns = [
                "rank_no",
                "skill",
                "active_jobs",
                "share_of_tech_jobs_pct",
                "as_of"
            ]
            st.dataframe(
                filtered_skills[display_columns],
                use_container_width=True,
                hide_index=True
            )

            make_download(
                filtered_skills.drop(columns=["match_key"], errors="ignore"),
                "careerscope_filtered_skills.csv",
                "⬇️ Download Skills CSV"
            )
        else:
            st.warning("No skills match your selected filters.")

    # =====================================================
    # 9. SALARY ANALYSIS PAGE
    # =====================================================

    elif page == "Salary Analysis":

        st.title("💰 Salary Analysis")
        st.caption("Explore salary statistics by category.")
        st.divider()

        category_names = {
            "overall": "Overall",
            "experience": "Experience",
            "role_family": "Role Family",
            "skill": "Skills"
        }

        category_order = [
            "overall",
            "experience",
            "role_family",
            "skill"
        ]

        available = (
            salaries["group_type"]
            .dropna()
            .astype(str)
            .str.strip()
            .str.lower()
            .unique()
            .tolist()
        )

        category_order = [
            category for category in category_order
            if category in available
        ]

        if not category_order:
            st.warning("No salary categories are available.")
        else:
            salary_type = st.selectbox(
                "Select Salary Category",
                category_order,
                format_func=lambda x: category_names.get(x, x)
            )

            filtered = salaries[
                salaries["group_type"].astype(str).str.strip().str.lower()
                == salary_type
            ].copy()

            if not filtered.empty:
                col1, col2, col3 = st.columns(3)
                col1.metric("Salary Categories", len(filtered))
                col2.metric(
                    "Average Median Salary",
                    f"₹{filtered['median_lpa'].mean():.2f} LPA"
                )
                col3.metric(
                    "Highest Median Salary",
                    f"₹{filtered['median_lpa'].max():.2f} LPA"
                )

                st.divider()
                st.subheader("📊 Median Salary Comparison")

                fig_salary = px.bar(
                    filtered,
                    x="group_name",
                    y="median_lpa",
                    color="median_lpa",
                    color_continuous_scale="Blues",
                    labels={
                        "group_name": "Category",
                        "median_lpa": "Median Salary (LPA)"
                    },
                    hover_data=["stated_salaries"]
                )
                fig_salary.update_layout(
                    xaxis_tickangle=-35,
                    coloraxis_showscale=False
                )
                st.plotly_chart(
                    style_chart(fig_salary, 500),
                    use_container_width=True
                )

                st.subheader("📈 Salary Quartile Comparison")
                quartile_data = filtered.melt(
                    id_vars=["group_name"],
                    value_vars=[
                        "lower_quartile_lpa",
                        "median_lpa",
                        "upper_quartile_lpa"
                    ],
                    var_name="Salary Measure",
                    value_name="Salary (LPA)"
                )

                quartile_names = {
                    "lower_quartile_lpa": "Lower Quartile",
                    "median_lpa": "Median",
                    "upper_quartile_lpa": "Upper Quartile"
                }
                quartile_data["Salary Measure"] = (
                    quartile_data["Salary Measure"].map(quartile_names)
                )

                fig_quartile = px.bar(
                    quartile_data,
                    x="group_name",
                    y="Salary (LPA)",
                    color="Salary Measure",
                    barmode="group",
                    color_discrete_sequence=[
                        "#38BDF8",
                        "#3B82F6",
                        "#818CF8"
                    ]
                )
                fig_quartile.update_layout(xaxis_tickangle=-35)
                st.plotly_chart(
                    style_chart(fig_quartile, 500),
                    use_container_width=True
                )

                st.subheader("📋 Salary Statistics Table")
                salary_columns = [
                    "group_name",
                    "stated_salaries",
                    "lower_quartile_lpa",
                    "median_lpa",
                    "upper_quartile_lpa"
                ]
                st.dataframe(
                    filtered[salary_columns],
                    use_container_width=True,
                    hide_index=True
                )

                make_download(
                    filtered,
                    "careerscope_salary_analysis.csv",
                    "⬇️ Download Salary CSV"
                )

    # =====================================================
    # 10. CAREER INSIGHTS PAGE
    # =====================================================

    elif page == "Career Insights":

        st.title("🚀 Career Insights")
        st.caption(
            "Explore the relationship between technology "
            "skill demand and salary statistics."
        )
        st.divider()

        if not skill_comparison.empty:
            col1, col2 = st.columns(2)

            top_paying = skill_comparison.nlargest(5, "median_lpa")

            with col1:
                st.subheader("💎 Top 5 Highest-Paying Skills")
                fig_pay = px.bar(
                    top_paying,
                    x="median_lpa",
                    y="skill",
                    orientation="h",
                    color_discrete_sequence=["#818CF8"],
                    labels={
                        "median_lpa": "Median Salary (LPA)",
                        "skill": "Skill"
                    }
                )
                fig_pay.update_layout(yaxis={"categoryorder": "total ascending"})
                st.plotly_chart(
                    style_chart(fig_pay, 430),
                    use_container_width=True
                )

            top_demand = skill_comparison.nlargest(5, "active_jobs")

            with col2:
                st.subheader("🔥 Top 5 Most-Demanded Skills")
                fig_demand = px.bar(
                    top_demand,
                    x="active_jobs",
                    y="skill",
                    orientation="h",
                    color_discrete_sequence=["#06B6D4"],
                    labels={
                        "active_jobs": "Active Jobs",
                        "skill": "Skill"
                    }
                )
                fig_demand.update_layout(
                    yaxis={"categoryorder": "total ascending"}
                )
                st.plotly_chart(
                    style_chart(fig_demand, 430),
                    use_container_width=True
                )

            st.divider()
            st.subheader("📈 Skill Demand vs Median Salary")

            fig_scatter = px.scatter(
                skill_comparison,
                x="active_jobs",
                y="median_lpa",
                size="stated_salaries",
                color="median_lpa",
                hover_name="skill",
                color_continuous_scale="Blues",
                labels={
                    "active_jobs": "Active Jobs",
                    "median_lpa": "Median Salary (LPA)",
                    "stated_salaries": "Stated Salaries"
                }
            )
            st.plotly_chart(
                style_chart(fig_scatter, 550),
                use_container_width=True
            )

            st.info(
                "This chart compares aggregated skill demand with salary "
                "statistics for matching skills. It does not show individual "
                "job postings or prove that higher demand causes higher salaries."
            )

            st.subheader("📋 Matched Skills Comparison")
            comparison_columns = [
                "skill",
                "active_jobs",
                "share_of_tech_jobs_pct",
                "stated_salaries",
                "median_lpa"
            ]
            st.dataframe(
                skill_comparison[comparison_columns],
                use_container_width=True,
                hide_index=True
            )

            make_download(
                skill_comparison[comparison_columns],
                "careerscope_skill_salary_comparison.csv",
                "⬇️ Download Comparison CSV"
            )
        else:
            st.warning(
                "No matching skill names were found between the demand "
                "and salary datasets. Check the skill names in both tables."
            )

    # =====================================================
    # 11. ABOUT PROJECT PAGE
    # =====================================================

    elif page == "About Project":

        st.title("ℹ️ About CareerScope")
        st.write(
            "CareerScope is a Job Market Intelligence project "
            "focused on India's technology employment market."
        )
        st.divider()

        st.subheader("🎯 Project Objectives")
        st.markdown("""
        - Identify in-demand technology skills.
        - Analyse salary statistics.
        - Compare salary by experience.
        - Compare technology role families.
        - Explore skill demand and salary together.
        - Help users understand technology career trends.
        """)

        st.divider()
        st.subheader("🗃️ Dataset Information")
        col1, col2 = st.columns(2)
        col1.metric("Skill Demand Records", len(skills))
        col2.metric("Salary Statistics Records", len(salaries))

        st.write("""
        The project uses aggregated Indian technology job-market data.

        The skills dataset contains active-job demand and percentage-share
        statistics.

        The salary dataset contains salary quartiles, median salary and
        stated salary sample counts.
        """)

        st.warning(
            "These are aggregated statistics, not a database of individual "
            "job postings. Results represent the supplied dataset snapshot."
        )

        st.divider()
        st.subheader("🛠️ Technology Stack")
        st.markdown("""
        | Technology | Purpose |
        |---|---|
        | MySQL | Database management |
        | SQL | Data querying and analysis |
        | Python | Data processing |
        | Pandas | Data analysis |
        | Streamlit | Dashboard development |
        | Plotly | Interactive visualizations |
        """)

        st.divider()
        st.subheader("📚 Data Source")
        st.markdown(
            "Dataset: [Jobspiq Public Data](https://github.com/jobspiq/jobspiq-public)"
        )
        st.markdown(
            "Dataset documentation: [Data README](https://github.com/jobspiq/jobspiq-public/blob/main/data/README.md)"
        )
        st.caption(
            "Data snapshot: 18 October 2026 | Observation window: 30 days | "
            "License: CC BY 4.0. Verify attribution requirements when "
            "publishing or redistributing the dataset."
        )

        st.divider()
        st.subheader("👩‍💻 Project Name")
        st.write("CareerScope – Job Market Intelligence")

except Exception as e:
    st.error(f"Dashboard Error: {e}")
    st.info(
        "Check your MySQL connection, password, database, "
        "table names and column names."
    )
