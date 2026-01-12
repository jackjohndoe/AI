# Deploying MIDE to Railway

## Quick Setup Guide

### Step 1: Prepare Your Project
1. Make sure all files are committed to Git
2. Ensure `requirements.txt` is up to date
3. The `Procfile` and `railway.json` are already created

### Step 2: Create Railway Account
1. Go to [railway.app](https://railway.app)
2. Sign up/login with GitHub
3. Click "New Project"

### Step 3: Deploy from GitHub
1. Select "Deploy from GitHub repo"
2. Choose your repository (or create one and push this code)
3. Railway will automatically detect it's a Python project

### Step 4: Configure Environment Variables
In Railway dashboard, go to your project → Variables tab and add:

```
OPENAI_API_KEY=your_openai_api_key_here
MIDE_PROVIDER=openai
MIDE_MODEL=gpt-3.5-turbo
MIDE_TEMPERATURE=0.7
MIDE_MAX_TOKENS=2000
```

**Important:** Railway will automatically set:
- `PORT` - The port to listen on
- `HOST` - Usually 0.0.0.0

### Step 5: Deploy
1. Railway will automatically build and deploy
2. Check the "Deployments" tab for logs
3. Once deployed, Railway will provide a public URL

### Step 6: Access Your App
- Railway provides a public URL like: `https://your-app-name.up.railway.app`
- You can also set a custom domain in Railway settings

## Alternative: Deploy from Local Directory

1. Install Railway CLI: `npm i -g @railway/cli`
2. Login: `railway login`
3. Initialize: `railway init`
4. Link project: `railway link`
5. Set variables: `railway variables set OPENAI_API_KEY=your_key`
6. Deploy: `railway up`

## Notes

- Railway provides free tier with $5 credit monthly
- The app will automatically restart on failure
- Logs are available in Railway dashboard
- Environment variables are secure and encrypted
- Railway handles HTTPS automatically

## Troubleshooting

- **Build fails**: Check that `requirements.txt` has all dependencies
- **App crashes**: Check logs in Railway dashboard
- **Port errors**: Railway sets PORT automatically, don't override it
- **API errors**: Verify your API keys are set correctly in Railway variables


