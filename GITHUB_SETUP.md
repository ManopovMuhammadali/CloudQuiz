# Publish CloudQuiz to GitHub

The project is ready locally, but a GitHub repository has not been created from this session. Create an empty repository in your GitHub account (for example, `CloudQuiz`) and copy its HTTPS URL.

From Terminal, after changing into the extracted `CloudQuiz_Project` folder:

```bash
git init -b main
git add .
git status
git commit -m "Build CloudQuiz cloud examination service"
git remote add origin <PASTE-YOUR-NEW-REPOSITORY-HTTPS-URL>
git push -u origin main
```

Check `git status` before committing. The `.gitignore` excludes `.env`, local SQLite databases, Python caches, and test caches. Never commit `.env` or real passwords.

After pushing, replace the GitHub repository placeholder in `CloudQuiz_Solo_Project_Plan.docx` with the actual URL, then upload the completed plan if the instructor requests the form separately.
