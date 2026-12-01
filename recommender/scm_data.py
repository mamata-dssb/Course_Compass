from typing import Dict

from curriculum_data import Module

SCM_FIXED_MODULES: Dict[str, Module] = {
    "MSCM-CO-11": Module(
        code="MSCM-CO-11", title="Business Intelligence", area="Core", ects=5.0, semesters=[1], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-CO-02": Module(
        code="MSCM-CO-02", title="Supply Chain Management and Logistics", area="Core", ects=5.0, semesters=[1], status="m",
        assessment="Written examination (120 min)", assessment_category="Written Exam",
        corequisites=["MSCM-RD-01"], coordinator="Dr. Stanislav Chankov",
    ),
    "MDE-CO-01": Module(
        code="MDE-CO-01", title="Big Data Challenge", area="Core", ects=5.0, semesters=[1], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        coordinator="Prof. Dr. Adalbert F.X. Wilhelm",
    ),
    "MSCM-MET-01": Module(
        code="MSCM-MET-01", title="Programming in Python", area="Math & Methods", ects=5.0, semesters=[1], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-RD-01": Module(
        code="MSCM-RD-01", title="Applied Modeling & Simulation", area="Research & Discovery", ects=5.0, semesters=[1], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        corequisites=["MSCM-CO-02"], coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-CAR-01-A": Module(
        code="MSCM-CAR-01-A", title="Communication and Presentation Skills for Executives", area="Career", ects=2.5, semesters=[1], status="m",
        assessment="Oral examination (30 min)", assessment_category="Presentation/Poster",
        coordinator="Dr. Georgi Dragolov",
    ),
    "CTLA-LANG-1": Module(
        code="CTLA-LANG-1", title="Language Skills I", area="Career", ects=2.5, semesters=[1], status="m",
        assessment="Various (Seminar assessment)", assessment_category="Various",
        coordinator="Language & Community Center",
    ),
    "MSCM-CO-03": Module(
        code="MSCM-CO-03", title="Trends & Challenges in Supply Chain Management", area="Core", ects=5.0, semesters=[2], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        prerequisites=["MSCM-CO-02", "MDE-CO-01"], coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-CO-04": Module(
        code="MSCM-CO-04", title="Advanced Supply Chain Management", area="Core", ects=5.0, semesters=[2], status="m",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        prerequisites=["MSCM-CO-02"], coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-CO-05": Module(
        code="MSCM-CO-05", title="Purchasing and Distribution", area="Core", ects=5.0, semesters=[2], status="m",
        assessment="Two term papers (2500 words each, 50% each)", assessment_category="Term Paper",
        prerequisites=["MSCM-CO-02"], coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-MET-02": Module(
        code="MSCM-MET-02", title="Research Methods", area="Math & Methods", ects=5.0, semesters=[2], status="m",
        assessment="Written examination (120 min)", assessment_category="Written Exam",
        coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-RD-02": Module(
        code="MSCM-RD-02", title="Supply Chain Engineering", area="Research & Discovery", ects=5.0, semesters=[2], status="m",
        assessment="Written examination (120 min, 50%) + Project report (2500 words, 50%)", assessment_category="Mixed (Exam + Code/Report)",
        prerequisites=["MSCM-CO-02"], coordinator="Dr. Stanislav Chankov",
    ),
    "MSCM-CAR-01-B": Module(
        code="MSCM-CAR-01-B", title="Academic Writing", area="Career", ects=2.5, semesters=[2], status="m",
        assessment="Term paper (2500 words)", assessment_category="Term Paper",
        coordinator="Dr. Georgi Dragolov",
    ),
    "CTLA-LANG-2": Module(
        code="CTLA-LANG-2", title="Language Skills II", area="Career", ects=2.5, semesters=[2], status="m",
        assessment="Various (Seminar assessment)", assessment_category="Various",
        coordinator="Language & Community Center",
    ),
    "MSCM-MET-04": Module(
        code="MSCM-MET-04", title="Supply Chain Optimization", area="Math & Methods", ects=5.0, semesters=[3], status="m",
        assessment="Written examination (120 min)", assessment_category="Written Exam",
        prerequisites=["MSCM-RD-02"], coordinator="Dr. Mahdi Homayouni",
    ),
    "MSCM-RD-03": Module(
        code="MSCM-RD-03", title="Research Project", area="Research & Discovery", ects=5.0, semesters=[3], status="m",
        assessment="Term paper (2500 words)", assessment_category="Term Paper",
        prerequisites=["MSCM-CAR-01-A", "MSCM-CAR-01-B"], coordinator="Dr. Georgi Dragolov",
    ),
    "MSCM-CAR-02": Module(
        code="MSCM-CAR-02", title="Sustainable & Ethical Business in Germany", area="Career", ects=5.0, semesters=[3], status="m",
        assessment="Written examination (60 min, 50%) + Term paper (10 pages, 50%)", assessment_category="Mixed (Exam + Code/Report)",
        coordinator="Max Schlenker",
    ),
    "MSCM-INT-01": Module(
        code="MSCM-INT-01", title="Internship", area="Internship", ects=10.0, semesters=[3], status="me",
        assessment="Project report (2000 words)", assessment_category="Project Report",
        coordinator="Prof. Dr. Yilmaz Uygun",
    ),
    "MSCM-THE-01": Module(
        code="MSCM-THE-01", title="Master Thesis", area="Master Thesis", ects=30.0, semesters=[4], status="m",
        assessment="Thesis (25000 words)", assessment_category="Thesis",
        coordinator="Dr. Georgi Dragolov",
    ),
}

SCM_ELECTIVE_MODULES: Dict[str, Module] = {
    "MSCM-CO-07": Module(
        code="MSCM-CO-07", title="Data Analytics in Supply Chain Management", area="Elective", ects=5.0, semesters=[3], status="me",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        prerequisites=["MDE-CO-08", "MSCM-MET-01"], coordinator="Prof. Dr.-Ing. Hendro Wicaksono",
        description=(
            "In recent years, big data has become a significant topic in supply chain management, as the amount of data "
            "generated in supply chain management practices has grown exponentially. Data analytics are techniques that apply "
            "data mining, statistical analysis, predictive analytics, and machine learning to uncover hidden patterns, "
            "correlations, trends, and other business-valuable information and knowledge from data."
        ),
    ),
    "MSCM-CO-08": Module(
        code="MSCM-CO-08", title="Sustainable Cities and Transportation", area="Elective", ects=5.0, semesters=[3], status="me",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        prerequisites=["MDE-CO-01"], coordinator="Prof. Dr.-Ing. Hendro Wicaksono",
        description=(
            "In recent years, cities around the world have been initiating and developing ideas and projects that use the word "
            "smart. These projects and ideas are characterized by technologies, such as green energy, artificial intelligence, "
            "internet-of-things, and self-driving vehicles, that require large amounts of data."
        ),
    ),
    "MSCM-CO-01": Module(
        code="MSCM-CO-01", title="Applied Project Management", area="Elective", ects=5.0, semesters=[3], status="me",
        assessment="Project report (2500 words)", assessment_category="Project Report",
        coordinator="Dr. Georgi Dragolov",
        description=(
            "Managing supply chains requires the handling of numerous projects as to scope, time, resources, costs, quality "
            "and risks. This module addresses all project management issues holistically; dealing with risk management in detail."
        ),
    ),
    "MDSSB-DSAI-01": Module(
        code="MDSSB-DSAI-01", title="Digital Transformation and Innovation", area="Elective", ects=5.0, semesters=[3], status="me",
        assessment="Term paper (3000 words)", assessment_category="Term Paper",
        coordinator="Prof. Dr. Christoph Lattemann",
        description=(
            "The goal of this module is to help students learn, understand, and practice data-driven innovation for customers "
            "and change processes at an individual and organizational level. This module helps students understand real-life "
            "challenges in a complex and digitized world with multiple stakeholder interests."
        ),
    ),
    "MDSSB-DSAI-02": Module(
        code="MDSSB-DSAI-02", title="Artificial Intelligence in Business and Society", area="Elective", ects=5.0, semesters=[3], status="me",
        assessment="Project report (3000 words)", assessment_category="Project Report",
        prerequisites=["MDSSB-DSOC-02", "MDSSB-MET-01"], coordinator="Prof. Dr. Adalbert F.X. Wilhelm",
        description=(
            "AI is one of the current key words that instills hopes for reshaping economies by promising to generate "
            "productivity gains, improve efficiency, and contribute to better lives. At the same time, AI is also fueling "
            "anxieties and ethical concerns about codifying and reinforcing existing biases and infringing human rights, "
            "along with exacerbating inequality, climate change, market concentration, and the digital divide."
        ),
    ),
}
