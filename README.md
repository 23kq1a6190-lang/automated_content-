# Automated Content Creation and Scheduling Agent

A Streamlit academic project that creates social-media content packages, prepares simple media assets, stores drafts in SQLite, schedules posts, and records engagement metrics.

## Features

- AI content generation with Anthropic when `ANTHROPIC_API_KEY` is configured.
- Local fallback content generation for testing without an API key.
- Content package: title, caption, recipe/details, hashtags, image prompt, video storyboard, and voice-over script.
- SQLite database for drafts, schedules, and analytics.
- Scheduling screen and in-app due-post checker (simulation only).
- Local cover-image generation with Pillow.
- Optional English text-to-speech voice-over with gTTS.

## Run in VS Code (Windows PowerShell)

```powershell
cd "C:\path\to\automated_content_creation_agent"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
streamlit run app.py
```

Add your Anthropic API key to `.env` as `ANTHROPIC_API_KEY=your_key_here`.
If no key is supplied, the app uses a local demo generator so you can test the workflow.

## Scheduling notes

The in-app scheduler checks due posts every 30 seconds while the Streamlit process is running. Keep the app open and running. For dependable production scheduling, move the scheduler to a separate always-on worker/server or use a task queue.

## Publishing notes

This starter uses **simulation mode**. It does not publish to Instagram, Facebook, LinkedIn, X, or YouTube. Real publishing requires official platform developer apps, permissions, account eligibility, access tokens, and platform-specific API implementation. Do not scrape websites or store access tokens in source code.

## GitHub

Create a new GitHub repository, then from this folder run:

```powershell
git init
git add .
git commit -m "Initial automated content creation agent"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Do not commit `.env`, API keys, database files, or generated private media.
