# Plan: Make MIDE Smarter and Faster

## Problem
1. Ollama timeout errors (120s timeout exceeded)
2. Current model (llama3.2) may be slow on some hardware
3. Need smarter, faster alternatives

## Solution Overview
1. Fix timeout issues with better error handling and retry logic
2. Add Groq API support (extremely fast, free tier, smarter models)
3. Add support for better Ollama models (llama3.1, qwen2.5, mistral-large)
4. Add model switching capability
5. Optimize Ollama configuration

## Implementation Steps

### 1. Fix Ollama Timeout Issues
**File: `mide/api_client.py`**
- Increase timeout from 120s to 300s (5 minutes) for long responses
- Add retry logic with exponential backoff
- Add better error handling with specific timeout error messages
- Use streaming timeout (separate from connection timeout)
- Add timeout configuration in Config

**File: `mide/config.py`**
- Add `OLLAMA_TIMEOUT` config (default 300)
- Add `OLLAMA_RETRY_ATTEMPTS` config (default 3)

### 2. Add Groq API Support
**Why Groq:**
- Extremely fast inference (up to 500 tokens/sec)
- Free tier available
- Smarter models (llama3.1-70b, mixtral-8x7b, gemma2)
- No local hardware requirements

**File: `mide/config.py`**
- Add `GROQ_API_KEY` environment variable
- Add `GROQ_MODELS` dictionary with available models:
  - `llama-3.1-70b-versatile` (smartest)
  - `mixtral-8x7b-32768` (fast, smart)
  - `gemma2-9b-it` (balanced)
- Add `groq` to DEFAULT_PROVIDER options

**File: `mide/api_client.py`**
- Add `_init_groq()` method
- Add `_groq_stream()` method using Groq's streaming API
- Integrate into `chat_stream()` method
- Add Groq to provider initialization

**File: `requirements.txt`**
- Add `groq>=0.4.0`

**File: `.env.example`**
- Add `GROQ_API_KEY=` entry
- Add `MIDE_PROVIDER=groq` option

### 3. Add Better Ollama Models
**File: `mide/config.py`**
- Update `OLLAMA_MODELS` to include:
  - `llama3.1` (smarter than llama3.2)
  - `qwen2.5` (excellent performance)
  - `mistral-large` (very capable)
  - `phi3-medium` (faster alternative)

### 4. Add Model Switching UI
**File: `web/app.py`**
- Add `/api/models` endpoint to list available models
- Add `/api/switch-model` endpoint to change model/provider

**File: `web/templates/chat.html`**
- Add model selector dropdown in header
- Show current model/provider
- Allow switching without restart

### 5. Optimize Ollama Configuration
**File: `mide/api_client.py`**
- Adjust `num_ctx` based on model (larger for smarter models)
- Add GPU acceleration hints if available
- Optimize temperature and other parameters per model

## Files to Modify

1. `mide/config.py` - Add Groq config, better Ollama models, timeout settings
2. `mide/api_client.py` - Fix timeout, add Groq support, optimize Ollama
3. `requirements.txt` - Add groq package
4. `.env.example` - Add Groq API key
5. `web/app.py` - Add model switching endpoints
6. `web/templates/chat.html` - Add model selector UI

## Benefits

1. **Faster**: Groq API provides 10-50x faster responses than local Ollama
2. **Smarter**: Access to larger models (70B parameters) without local hardware
3. **Reliable**: Better timeout handling prevents crashes
4. **Flexible**: Switch between local (Ollama) and cloud (Groq) as needed
5. **Free**: Groq free tier is generous

## Testing

1. Test timeout fixes with long queries
2. Test Groq API integration
3. Test model switching
4. Compare speed: Ollama vs Groq
5. Verify error handling

## Notes

- Groq requires internet connection
- Ollama remains available for offline use
- User can switch providers via UI or .env file
- Groq free tier: 14,400 requests/day


