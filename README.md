# CareerScope – Job Market Intelligence

An interactive data analytics dashboard for exploring India's technology job market using Python, MySQL, Streamlit and Plotly.

## 📌 Project Overview

CareerScope is a Job Market Intelligence dashboard designed to analyze India's technology job market. It provides insights into in-demand technical skills, salary trends, and career opportunities using aggregated job-market data.

## 🎯 Objectives

- Identify the most demanded technical skills in India.
- Analyze salary trends across experience levels.
- Explore the relationship between skill demand and salaries.
- Present job-market insights through interactive visualizations.

## 🚀 Key Features

1. **Overview:** Displays important job-market metrics and key highlights.
2. **Skills Analysis:** Explores and filters technical skills based on job demand.
3. **Salary Analysis:** Compares salary statistics across different categories.
4. **Career Insights:** Explores relationships between skill demand and salary trends.
5. **About Project:** Provides project information and dataset details.

## 📊 Dashboard Screenshots

### 1. Overview
![Overview](output/overview.png)

### 2. Skills Analysis
![Skills Analysis](output/skills%20analysis.png)

### 3. Salary Analysis
![Salary Analysis](output/Salary%20Analysis.png)

### 4. Career Insights
![Career Insights](output/Career%20Insights.png)

### 5. About Project
![About Project](output/About%20Project.png)

## 🛠️ Technologies Used

- Python
- Streamlit
- MySQL
- Pandas
- Plotly
- python-dotenv

## 📂 Dataset

The project uses aggregated India technology job-market data from Jobspiq.

**Dataset Source:**  
https://github.com/jobspiq/jobspiq-public

The dataset includes:
- Skill-demand statistics
- Technology salary statistics

The data represents aggregated market information rather than individual job postings.

## 📁 Project Structure

```text
CareerScope/
│
├── dashboard/
│   └── app.py
│
├── data/
│   ├── skills-demand-india.csv
│   └── tech-salaries-stated-india.csv
│
├── output/
│   ├── Overview.png
│   ├── Skills Analysis.png
│   ├── Salary Analysis.png
│   ├── Career Insights.png
│   └── About Project.png
│
├── src/
│
├── .gitignore
├── README.md
└── requirements.txt
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/29-shreya/CareerScope-Job-Market-Intelligence.git
```

### 2. Navigate to the Project Folder

```bash
cd CareerScope-Job-Market-Intelligence
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure MySQL

Start your MySQL server and configure your database credentials in a local `.env` file:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=careerscope
```

Make sure the MySQL database and required tables are configured before running the application.

### 5. Run the Dashboard

```bash
streamlit run dashboard/app.py
```

## 📈 Project Outcome

CareerScope transforms aggregated job-market data into interactive visual insights, helping users explore technical skill demand, salary trends and career opportunities in India's technology sector.

---

**Developed using Python, MySQL, Streamlit and Plotly.**
