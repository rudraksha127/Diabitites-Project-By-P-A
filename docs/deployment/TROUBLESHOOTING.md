# Deployment Troubleshooting & Diagnostics

This guide covers common issues encountered during local development and production deployment of MIND-DM.

---

## 1. CORS Errors in Browser Console

### Symptom:
`Access to fetch at 'https://...onrender.com/...' from origin 'https://...vercel.app' has been blocked by CORS policy.`

### Root Cause:
The backend `CORS_ORIGINS` environment variable does not include the Vercel domain making the request.

### Solution:
1. In the Render Dashboard, go to your Web Service → **Environment**.
2. Update `CORS_ORIGINS` to include your Vercel URL or wildcard pattern:
   ```text
   CORS_ORIGINS=https://*.vercel.app,https://your-custom-domain.com,http://localhost:5173
   ```
3. Save changes. Render will automatically redeploy the service.

---

## 2. White Screen / 404 on Deep Linking on Vercel

### Symptom:
Navigating to `https://mind-dm.vercel.app/` works, but refreshing while on `https://mind-dm.vercel.app/workflow` or `/patients` produces a 404 Not Found error.

### Root Cause:
Single Page Applications (SPAs) use client-side routing. Direct requests to `/workflow` must be rewritten to `/index.html`.

### Solution:
Ensure `frontend/vercel.json` exists with the rewrite rule:
```json
{
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ]
}
```

---

## 3. Render Free Tier Cold Starts

### Symptom:
The first API request takes 30–50 seconds to return, but subsequent requests respond in under 100ms.

### Root Cause:
Render Free tier instances spin down to zero after 15 minutes of inactivity.

### Solutions:
1. **Pinger / Uptime Service**: Setup a free monitor at [UptimeRobot](https://uptimerobot.com) to ping `https://<your-service>.onrender.com/health/live` every 10 minutes.
2. **Upgrade to Render Starter**: Upgrading to the $7/month Starter plan keeps instances active 24/7 with zero spin-downs.

---

## 4. Windows AppLocker or Python DLL Errors During Local Setup

### Symptom:
`ImportError: DLL load failed: An Application Control policy has blocked this file.`

### Root Cause:
Windows AppLocker policies frequently restrict binary execution from temporary directories or unauthorized `.venv` virtual environments.

### Solution:
Use an approved system Python binary:
```powershell
# Verify Python version
C:\Users\<username>\AppData\Local\Programs\Python\Python312\python.exe --version

# Run tests using the system Python binary
& C:\Users\<username>\AppData\Local\Programs\Python\Python312\python.exe -m pytest backend/tests/api backend/tests/clinical -q
```

---

## 5. Render Deploy Fails with "ModuleNotFoundError: No module named 'mind_dm'"

### Symptom:
`ModuleNotFoundError: No module named 'mind_dm'` during start command execution.

### Root Cause:
The Render Root Directory was not configured to `backend`, or the build command did not run `pip install -e .`.

### Solution:
1. Verify **Root Directory** in Render settings is set to `backend`.
2. Verify **Build Command** is:
   ```bash
   pip install --upgrade pip setuptools wheel && pip install -e ".[api,inference]"
   ```
3. Verify **Start Command** is:
   ```bash
   uvicorn mind_dm.api.app:app --host 0.0.0.0 --port $PORT --workers 2
   ```
