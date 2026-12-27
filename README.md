# CareerScope – Job Market Intelligence

## Project Overview
CareerScope is a data analytics dashboard that provides insights into India's technology job market. It helps users understand in-demand technical skills, salary trends, and career opportunities using real-world aggregated job-market data.

## Objectives
- Identify the most demanded technical skills in India.
- Analyze salary trends across experience levels.
- Compare skill demand with salary information.
- Present job-market insights through interactive visualizations.

## Key Features
1. **Overview:** Displays job-market metrics and key highlights.
2. **Skills Analysis:** Explore and filter skills by job demand.
3. **Salary Analysis:** Compare salary statistics across categories.
4. **Career Insights:** Analyze the relationship between skill demand and salary.
5. **About Project:** Provides dataset details and project information.

## Technologies Used
- Python
- Streamlit
- MySQL
- Pandas
- Plotly

## Dataset
The project uses aggregated India technology job-market data from Jobspiq.

Source: https://github.com/jobspiq/jobspiq-public

The dataset includes skill-demand statistics and salary statistics. It represents aggregated market information, not individual job postings.

## Project Structure
```text
CareerScope/
├── dashboard/
│   └── app.py
├── data/
│   ├── skills-demand-india.csv
│   ├── tech-salaries-stated-india.csv
│   └── job_postings.csv
├── output/
│   ├── overview.png
│   ├── skills_analysis.png
│   ├── salary_analysis.png
│   ├── career_insights.png
│   └── about_project.png
└── README.md
```

## How to Run
1. Install the required Python packages.
2. Start your MySQL server.
3. Configure your database connection.
4. Run the following command:

```bash
streamlit run dashboard/app.py
```

## Project Outcome
CareerScope transforms aggregated job-market data into interactive visual insights, helping users explore skill demand and salary trends in India's technology sector.