param(
    [string]$RemoteUrl = 'https://github.com/aryanraj4321/Used-Car-Prediction.git'
)

Write-Output "Running git push helper in: $(Get-Location)"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Write-Error "Git is not installed or not in PATH. Install Git (https://git-scm.com/) and re-run this script."
    exit 1
}

# Initialize repo if needed
if (-not (Test-Path .git)) {
    git init
    Write-Output "Initialized new git repository"
}

# Make sure .gitignore exists (won't overwrite)
if (-not (Test-Path .gitignore)) {
    @"
# Python / project ignores
__pycache__/
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/
build/
dist/
*.egg-info/

# Jupyter
.ipynb_checkpoints/

# Logs and temporary files
*.log
streamlit.*.out.log
streamlit.*.err.log

# macOS
.DS_Store
"@ | Out-File -Encoding utf8 .gitignore
    Write-Output "Wrote default .gitignore"
}

# Stage and commit
git add .
try {
    git commit -m "Initial commit: Used Car Price app" -q
} catch {
    Write-Output "No changes to commit or commit failed: $_"
}

# Add/replace remote and push
git remote remove origin 2>$null
git remote add origin $RemoteUrl
git branch -M main

Write-Output "About to push to: $RemoteUrl"
Write-Output "If authentication is required, you'll be prompted. For a smoother push use a PAT in the URL or setup credential manager."

git push -u origin main

Write-Output "Push finished (check output above for errors)."
