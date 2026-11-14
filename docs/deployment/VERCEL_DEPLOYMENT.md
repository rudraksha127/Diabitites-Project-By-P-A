# Vercel Frontend Deployment Guide

This guide walks through configuring and deploying the MIND-DM React application on Vercel.

---

## 1. Quick Setup via Vercel Dashboard

1. Log in to [Vercel](https://vercel.com).
2. Click **Add New...** → **Project**.
3. Import your GitHub repository: `rudraksha127/Diabitites-Project-By-P-A`.
4. Configure the project settings:
   - **Framework Preset**: `Vite`
   - **Root Directory**: Click *Edit* and select `frontend` (CRITICAL).
   - **Build Command**: `npm run build` (default).
   - **Output Directory**: `dist` (default).
   - **Install Command**: `npm install` (default).
5. Add **Environment Variables**:
   - `VITE_API_BASE_URL`: The URL of your deployed Render backend (e.g. `https://mind-dm-backend.onrender.com`).
   - `VITE_APP_ENV`: `production`
6. Click **Deploy**.

---

## 2. Deployment via Vercel CLI

Alternatively, deploy using the official Vercel CLI from your terminal:

```bash
# Navigate to the frontend directory
cd frontend

# Log in to Vercel
npx vercel login

# Link and deploy preview
npx vercel

# Deploy to production
npx vercel --prod
```

When prompted by the CLI:
- **Set up and deploy?**: `yes`
- **Which scope?**: Choose your personal or team account
- **Link to existing project?**: `no` (or `yes` if linking to an existing project)
- **What's your project's name?**: `mind-dm-frontend`
- **In which directory is your code located?**: `./` (since you ran it from `frontend/`)

---

## 3. Configuration Details (`frontend/vercel.json`)

The repository includes `frontend/vercel.json` with pre-configured settings:

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "framework": "vite",
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "rewrites": [
    {
      "source": "/(.*)",
      "destination": "/index.html"
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Frame-Options",
          "value": "DENY"
        },
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        },
        {
          "key": "Referrer-Policy",
          "value": "strict-origin-when-cross-origin"
        },
        {
          "key": "X-CDS-Statutory-Notice",
          "value": "Non-Device CDS under US FDA 520(o) and CDSCO Medical Device Rules 2017. Registered Medical Practitioner retains final clinical judgment."
        }
      ]
    }
  ]
}
```

### Why SPA Rewrites Are Required
Because MIND-DM utilizes client-side routing (`/workflow`, `/patients`, `/dashboard`), standard deep links directly requested from the browser (e.g., reloading on `/workflow`) require Vercel to route requests to `/index.html`.

---

## 4. Verification Post-Deployment

After deployment completes:
1. Open the Vercel production URL (e.g. `https://mind-dm-frontend.vercel.app`).
2. Verify that the **DiaRisk AI Clinical Dashboard** loads immediately.
3. Click **Research Pipeline** in the header to navigate to `/workflow`.
4. Click **Patient Workspace** to review the 8-section patient breakdown (`/patients`).
5. Open browser developer tools (`F12` → Network tab): verify that API requests point to your configured `VITE_API_BASE_URL`.
