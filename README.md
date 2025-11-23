# Used Car Price Predictor

This workspace contains a Streamlit app (`app.py`) and a training notebook (`used_car_price_prediction.ipynb`) for predicting used car selling prices.

Quick start (Windows PowerShell)

1. Open PowerShell and change directory to the project folder:

```powershell
cd 'c:\Users\aryan\OneDrive\Desktop\Project 5th sem\output_files'
```

2. (Optional) Create a virtual environment and activate it.

3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Run the Streamlit app (headless on port 8503):

```powershell
# Start in background and write logs to streamlit.log
Start-Process -FilePath python -ArgumentList '-m','streamlit','run','app.py','--server.port','8503','--server.headless','true' -RedirectStandardOutput 'streamlit.log' -RedirectStandardError 'streamlit.log' -WindowStyle Hidden
# Follow logs
Get-Content .\streamlit.log -Tail 200 -Wait
```

Alternatively, use the provided helper:

```powershell
.\run_app.ps1
Get-Content .\streamlit.log -Tail 200 -Wait
```

Notes

- If the app complains about missing `model_columns.pkl` or `car_price_model.pkl`, re-run the training notebook cell that saves these files (last cell in `used_car_price_prediction.ipynb`) or run the notebook end-to-end.
- The pickled model may have been saved with a different scikit-learn version. If you see a warning about versions when starting the app, re-run the notebook in the current environment to re-pickle the model.
- `plotly` is used for interactive charts. If charts don't show or you want better interactivity, ensure `plotly` is installed via `pip`.

Troubleshooting

- If the app fails to start, open `streamlit.log` to inspect the error.
- If you cannot access the app in the browser, check the port (default 8503) and firewall settings.

Files

- `app.py` — Streamlit app (prediction UI + dashboard)
- `used_car_price_prediction.ipynb` — Notebook that trains the model and now saves `model_columns.pkl` and `car_price_model.pkl` when re-run
- `car data.csv` — dataset (if present) used for charts and training
- `car_price_model.pkl` — pickled estimator used by the app (if present)
- `model_columns.pkl` — pickled list of training feature columns
- `requirements.txt` — Python dependencies
- `run_app.ps1` — PowerShell helper to start the app

If you'd like, I can start the app now and tail the logs for you.