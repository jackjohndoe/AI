# Railway Deployment Guide for MIDE

## Quick Start (5 minutes)

### Step 1: Prepare Your Code
Your code is already configured for Railway! Just make sure everything is committed:

```bash
git add .
git commit -m "Ready for Railway deployment"
git push origin main
```

### Step 2: Create Railway Account
1. Go to [railway.app](https://railway.app)
2. Click "Start a New Project"
3. Sign up with GitHub (recommended) or email

### Step 3: Deploy from GitHub
1. In Railway dashboard, click "New Project"
2. Select "Deploy from GitHub repo"
3. Choose your repository (or authorize GitHub if first time)
4. Railway will automatically detect Python/Flask

### Step 4: Configure Environment Variables
In Railway dashboard → Your Project → Variables tab, add:

**For Ollama (won't work on Railway - Ollama is local only):**
```
MIDE_PROVIDER=ollama
MIDE_MODEL=llama3.2
OLLAMA_BASE_URL=http://localhost:11434
```

**OR Use Cloud AI Provider (Recommended for Railway):**

**Option A: OpenAI**
```
MIDE_PROVIDER=openai
MIDE_MODEL=gpt-3.5-turbo
OPENAI_API_KEY=your_openai_api_key_here
```

**Option B: Anthropic Claude**
```
MIDE_PROVIDER=anthropic
MIDE_MODEL=claude-3-haiku
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

**Optional Settings:**
```
MIDE_TEMPERATURE=0.7
MIDE_MAX_TOKENS=2000
MIDE_MAX_HISTORY=50
```

### Step 5: Deploy
1. Railway automatically builds and deploys
2. Check "Deployments" tab for build logs
3. Wait for "Deploy Successful" message

### Step 6: Get Your Public URL
1. Railway provides a public URL automatically
2. Click on your service → "Settings" → "Generate Domain"
3. Your app will be available at: `https://your-app-name.up.railway.app`

### Step 7: Test Your Deployment
1. Open the public URL in your browser
2. You should see the MIDE chat interface
3. Try sending a message to test

## Important Notes

### Ollama Won't Work on Railway
- Ollama runs locally on your computer
- Railway servers can't access your local Ollama
- **Solution:** Use a cloud AI provider (OpenAI, Anthropic, or Groq)

### Railway Free Tier
- $5 credit monthly
- Perfect for testing
- Auto-sleeps after inactivity (wakes on request)

### Automatic Configuration
Railway automatically sets:
- `PORT` - The port your app listens on
- `HOST` - Usually `0.0.0.0`
- Your app already reads these correctly!

## Troubleshooting

### Build Fails
- Check `requirements.txt` has all dependencies
- Check Railway build logs for specific errors
- Ensure Python version is compatible (runtime.txt specifies 3.11)

### App Crashes
- Check Railway logs in dashboard
- Verify environment variables are set correctly
- Ensure API keys are valid (if using cloud providers)

### Port Errors
- Railway sets `PORT` automatically - don't override it
- Your `config.py` already reads `PORT` from environment

### API Calls Fail
- If using Ollama: Switch to cloud provider (OpenAI/Anthropic)
- Check API keys are set correctly
- Verify provider name matches (`openai`, `anthropic`, or `ollama`)

## Files Already Configured

✅ `Procfile` - Tells Railway how to start: `web: python start_server.py`
✅ `railway.json` - Railway configuration
✅ `start_server.py` - Handles Railway environment
✅ `requirements.txt` - All Python dependencies
✅ `runtime.txt` - Python version (3.11)
✅ `mide/config.py` - Reads Railway environment variables

## Next Steps After Deployment

1. **Test the interface** - Make sure UI loads correctly
2. **Test chat** - Send a message to verify AI responses
3. **Monitor logs** - Check Railway dashboard for any errors
4. **Share URL** - Share with others to test!

## Need Help?

- Railway Docs: https://docs.railway.app
- Railway Discord: https://discord.gg/railway
- Check Railway dashboard logs for detailed error messages

