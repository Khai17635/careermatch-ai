"""Fictional examples for the interactive tour."""

from .engine import Job

RESUME = """Technical skills
Python, SQL, Excel, Power BI, Pandas, Git, Statistics, Data visualization
Experience
Reporting intern • Built SQL views and a weekly Power BI dashboard for a retail team.
Automated Excel checks with Python and reduced review time by 20%.
Projects
Used Pandas to clean 6,000 records and visualize product returns.
Education
BSc in Information Systems"""

VI_RESUME = """Kỹ năng
Python, SQL, Excel, Power BI, Pandas, Git, Thống kê, Trực quan hóa dữ liệu
Kinh nghiệm
Thực tập báo cáo • Tạo truy vấn SQL và báo cáo tuần trên Power BI cho nhóm bán lẻ.
Tự động hóa kiểm tra Excel bằng Python, giảm 20% thời gian rà soát.
Dự án
Dùng Pandas làm sạch 6.000 bản ghi và phân tích hàng trả lại.
Học vấn
Cử nhân Hệ thống thông tin"""

OPENINGS = [
    Job(
        "Data Analyst",
        "Required: SQL, Excel, Python, Power BI, Statistics, Tableau\nPreferred: Git, Pandas, Communication",
    ),
    Job(
        "Analytics Engineer",
        "Required: SQL, dbt, Python, Git, BigQuery\nPreferred: Airflow, Power BI",
    ),
    Job(
        "BI Developer",
        "Yêu cầu: Power BI, SQL, Excel, Trực quan hóa dữ liệu\nƯu tiên: Tableau, Giao tiếp",
    ),
    Job(
        "Data Scientist",
        "Required: Python, Statistics, Pandas, Machine Learning, SQL\nPreferred: Scikit-learn, PyTorch",
    ),
    Job("Backend Developer", "Yêu cầu: Python, FastAPI, PostgreSQL, Docker\nƯu tiên: Git, Linux"),
    Job(
        "Product Analyst",
        "Required: SQL, Excel, A/B testing, Statistics\nPreferred: Power BI, Communication",
    ),
]
