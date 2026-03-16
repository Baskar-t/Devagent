# v22.2 Live GitHub and Slack Testing Guide

## 1. Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Optional tools for live GitHub
Install:
- git
- GitHub CLI (`gh`)

Authenticate:
```bash
gh auth login
```

## 3. Configure environment
Copy the sample file:
```bash
cp .env.example .env
```

Set these values for live Slack:
```env
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/...
SLACK_ENABLE_LIVE=true
```

Set these values for live GitHub:
```env
GITHUB_TOKEN=your_token
GITHUB_REPO=owner/repo
GITHUB_BASE_BRANCH=main
GITHUB_ENABLE_LIVE=true
```

## 4. Initialize database and run app
```bash
python scripts/init_db.py
python -m uvicorn app.main:app --reload
```

## 5. Test Slack live automation
Create a run with any goal.
After the run completes:
- open the run page
- check `Execution` -> `Integration Summary`
- confirm Slack status is `sent`
- confirm the message appears in Slack

## 6. Test GitHub live automation
Use a goal that generates files, for example:
```text
Create a terraform code for EC2 creation in AWS
```

After the run completes:
- open `Execution` -> `Integration Summary`
- confirm GitHub status is `pr_created`
- check the repository for:
  - pushed branch
  - created PR

## 7. Safe fallback behavior
If GitHub or Slack live settings are missing, the app should stay in:
- `dry_run`
and should not fail the run.

## 8. Security reminder
Do not commit `.env` or secrets.
Use a test repository and test Slack channel/webhook first.
