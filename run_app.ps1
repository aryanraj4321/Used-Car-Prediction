# Run helper for the Used Car Price Predictor app
# Usage: Open PowerShell, cd to this folder and run: .\run_app.ps1

# 1) (Optional) Ensure dependencies are installed
python -m pip install -r requirements.txt

# 2) Start Streamlit in headless mode on port 8503, write logs to streamlit.log
# Use cmd /c "echo.| ..." to bypass Streamlit onboarding prompt in some environments
cmd /c "echo.| python -m streamlit run app.py --server.port 8503 --server.headless true > streamlit.log 2>&1"

Write-Output "Streamlit started (logs -> streamlit.log). Use Get-Content streamlit.log -Tail 200 -Wait to follow logs."