# Push this project to GitHub

Recommended steps to upload the project to your GitHub repository `https://github.com/aryanraj4321/Used-Car-Prediction`.

1) Install Git (if not already installed):

   - Download and install: https://git-scm.com/
   - During install, enable "Use Git from the Windows Command Prompt" (adds git to PATH).

2) Open PowerShell and change to the project folder (where `app.py` and other files live):

```powershell
cd 'C:\Users\aryan\OneDrive\Desktop\Project 5th sem\output_files'
```

3) Run the helper script to init/commit/push. The default remote is set to your repo URL.

```powershell
.\git_push.ps1
```

Notes about authentication:

- If the repo is public and you have push access, Git will prompt for your GitHub username/password. Modern GitHub requires a Personal Access Token (PAT) instead of password for HTTPS pushes. Create a PAT with the `repo` scope and use it as your password when prompted.
- To avoid being prompted, you can embed a PAT in the remote URL (not recommended to store plaintext):

```powershell
git remote remove origin
git remote add origin https://<USERNAME>:<PAT>@github.com/aryanraj4321/Used-Car-Prediction.git
git push -u origin main
```

Alternative (web upload):

- If you prefer not to use Git locally, create a ZIP of the folder (exclude `*.log` files) and upload via GitHub web UI when creating or uploading to the repository.

Troubleshooting:

- If `git` is not found, install Git and re-run the script.
- If `git push` fails with permission errors, verify you have write access to the target repository and use a PAT.
