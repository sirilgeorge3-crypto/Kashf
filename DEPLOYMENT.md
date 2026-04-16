# Kashf Deployment Guide (Render and Railway)

This project is a Streamlit app and can be hosted reliably on Render or Railway.

Vercel is not recommended for the current codebase because Streamlit expects a long-running Python web process, while Vercel is primarily optimized for serverless workloads.

## Quick Decision

1. Use Render if you want simple web-service style hosting with clear logs and stable Python runtime defaults.
2. Use Railway if you want fast GitHub deployments and flexible project-level environment management.

## Pre-Deployment Checklist

1. Push your project to GitHub.
2. Ensure these files are in the repo root:
   - app.py
   - requirements.txt
3. Confirm requirements are up to date:
   - streamlit==1.28.1
   - groq
   - python-dotenv==1.0.0
   - requests>=2.31.0
4. Do not commit secrets in .env.
5. Rotate any secret that was shared publicly.

## Required and Optional Environment Variables

Required for app usage:

1. GROQ_API_KEY

Optional defaults for easier user experience:

1. GROQ_MODEL (default used in app if omitted)
2. UNIPILE_ACCESS_TOKEN
3. UNIPILE_API_BASE_URL
4. UNIPILE_LINKEDIN_ACCOUNT_ID

Recommended defaults:

1. GROQ_MODEL=llama-3.1-8b-instant
2. UNIPILE_API_BASE_URL=https://api19.unipile.com:14923/api/v1

## Render Deployment (Step by Step)

### A) Dashboard Method

1. Go to Render and sign in.
2. Click New and choose Web Service.
3. Connect your GitHub account and select this repository.
4. Configure service settings:
   - Runtime: Python
   - Region: choose nearest to your users
   - Branch: main
   - Build Command: pip install -r requirements.txt
   - Start Command: streamlit run app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true
5. In Environment Variables, add:
   - PYTHON_VERSION=3.11.9
   - GROQ_API_KEY=your_key
   - GROQ_MODEL=llama-3.1-8b-instant
   - UNIPILE_API_BASE_URL=https://api19.unipile.com:14923/api/v1 (optional)
   - UNIPILE_LINKEDIN_ACCOUNT_ID=your_account_id (optional)
   - UNIPILE_ACCESS_TOKEN=your_token (optional)
6. Click Create Web Service.
7. Wait for build and deploy logs to finish.
8. Open the generated Render URL and verify app loads.

### B) Blueprint Method (render.yaml)

1. Keep render.yaml in the repo root.
2. In Render, choose New and Blueprint.
3. Select repository and create blueprint.
4. Add missing secret values in dashboard env settings.
5. Redeploy if needed after setting secrets.

## Railway Deployment (Step by Step)

### A) Dashboard Method

1. Go to Railway and sign in.
2. Click New Project.
3. Select Deploy from GitHub repo.
4. Choose this repository.
5. Open the service settings and set Start Command:
   - streamlit run app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true
6. Add environment variables:
   - GROQ_API_KEY=your_key
   - GROQ_MODEL=llama-3.1-8b-instant
   - UNIPILE_API_BASE_URL=https://api19.unipile.com:14923/api/v1 (optional)
   - UNIPILE_LINKEDIN_ACCOUNT_ID=your_account_id (optional)
   - UNIPILE_ACCESS_TOKEN=your_token (optional)
7. Wait for deployment to finish.
8. Click Generate Domain and open the public URL.

### B) Config File Method

1. Keep Procfile and railway.json in the repo root.
2. Deploy from GitHub in Railway.
3. Railway will use Nixpacks and your configured start command.
4. Set secrets in Railway Variables.

## Post-Deployment Validation

1. Open app URL.
2. Verify sidebar loads and theme is applied.
3. Test Groq key validation flow.
4. Test Unipile Test Connection button.
5. Run one full Source and Reach cycle with a short query.

## Important Security Notes for Public Access

1. Do not hardcode provider keys in code.
2. If this will be used by many users, avoid shared master keys in environment variables.
3. Prefer user-provided keys in sidebar for multi-tenant usage.
4. Add authentication before broad public rollout.
5. Add usage/rate controls to prevent accidental billing spikes.

## Troubleshooting

### App boots but shows no content

1. Check logs for Python import errors.
2. Confirm requirements.txt installed successfully.

### Streamlit fails to bind port

1. Confirm start command includes --server.port $PORT.
2. Confirm --server.address 0.0.0.0 is present.

### Groq errors in production

1. Confirm GROQ_API_KEY is present in host environment variables.
2. Check account quota and model availability.

### Unipile 401 or 403

1. Confirm UNIPILE_API_BASE_URL matches your DSN.
2. Confirm token/account id are valid.
3. Use classic mode if recruiter/sales_navigator features are not subscribed.

## Recommended Production Next Steps

1. Add login (email or SSO) before opening to all users.
2. Add basic request throttling.
3. Add centralized logs/alerts.
4. Add a simple status page/check endpoint.
