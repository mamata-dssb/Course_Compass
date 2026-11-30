Study planner, elective recommender and the app (Daniel).

- `app.py` is the Streamlit app with all four tabs.
- `planner_engine.py` scores the electives and builds and checks the 4 semester plan.
- `curriculum_data.py` holds the DSSB modules, taken from the DSSB MSc Handbook 2026.

Run the app from the main folder, after the setup in the main `README.md`:

```
python -m streamlit run recommender/app.py
```
