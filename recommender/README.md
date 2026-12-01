Study planners, elective recommenders and the app (Daniel, SCM part added by Mamata).

- `app.py` is the Streamlit app with all four tabs.
- `planner_engine.py` scores the electives and builds and checks the 4 semester plan.
- `curriculum_data.py` holds the DSSB modules, taken from the DSSB MSc Handbook 2026.
- `scm_data.py` holds the SCM modules, taken from the SCM MSc Handbook 2026.
- `scm_app.py` is the SCM planner, recommender and catalog, shown when MSc SCM is selected in the sidebar.

Run the app from the main folder, after the setup in the main `README.md`:

```
python -m streamlit run recommender/app.py
```
