# Switch MIDE to Use Anthropic Claude (Free Alternative)

## Why Switch?
- OpenAI quota exhausted (Error 429)
- Anthropic offers free tier
- Claude is equally capable

## Step 1: Get Anthropic API Key

1. Go to: https://console.anthropic.com/
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy the key (starts with `sk-ant-...`)

## Step 2: Update .env File

Replace your current `.env` file with:

```
ANTHROPIC_API_KEY=your_anthropic_key_here
MIDE_PROVIDER=anthropic
MIDE_MODEL=claude-3-haiku
MIDE_TEMPERATURE=0.7
MIDE_MAX_TOKENS=2000
```

**Available Claude Models:**
- `claude-3-haiku` - Fastest, cheapest (recommended)
- `claude-3-sonnet` - Balanced
- `claude-3-opus` - Most capable

## Step 3: Restart Server

The server will automatically use Anthropic instead of OpenAI.

## Step 4: Test

Try chatting with MIDE - it should work with Claude now!

---

## Alternative: Add Credits to OpenAI

If you prefer to stick with OpenAI:

1. Go to: https://platform.openai.com/account/billing
2. Add payment method
3. Add credits ($5 minimum)
4. Your existing API key will work again


