# How to Launch on RapidAPI & Collect Payouts (Step-by-Step)

RapidAPI has 4+ million developers. Here is how to host this API for free, list it on RapidAPI, and configure your payouts.

---

## Step 1: Deploy the Code for Free (Render.com or Railway.app)

1. Go to [Render.com](https://render.com) (or [Railway.app](https://railway.app)) and create a free account.
2. Click **New +** $\rightarrow$ **Web Service**.
3. Upload/link the code from `rapidapi-web-extractor`:
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Once deployed, Render gives you a live public URL (e.g., `https://your-api.onrender.com`).
   - Test it by visiting `https://your-api.onrender.com/` in your browser. It should say: `{"status": "online"}`.

---

## Step 2: Register as an API Provider on RapidAPI (Free)

1. Go to [https://rapidapi.com](https://rapidapi.com) and create an account.
2. Choose an anonymous developer username (e.g. `DataExtractLab` or `ApexAPIs`).
3. Click **My APIs** (top-right) $\rightarrow$ **Add New API**.
   - **API Name:** `Universal Web Scraper & Markdown Extractor`
   - **Brief Description:** `Extract clean Markdown, OpenGraph metadata, and contact details from any web URL.`
   - **Category:** `Data` or `Tools`
4. In the **Base URL** field, paste your Render URL: `https://your-api.onrender.com`.

---

## Step 3: Add the Endpoint on RapidAPI

1. Go to **Endpoints** $\rightarrow$ **Create REST Endpoint**.
2. Set:
   - **Method:** `POST`
   - **Path:** `/v1/extract`
   - **Description:** `Extract clean Markdown and emails from any URL`
   - **Request Body (JSON):**
     ```json
     {
       "url": "https://example.com",
       "include_markdown": true,
       "include_contacts": true
     }
     ```

---

## Step 4: Set Your Pricing Tiers (The $1,000/Month Formula)

Go to the **Plans & Pricing** tab on RapidAPI and create 3 plans:

| Plan | Price | Monthly Limit | Overage Fee | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Basic** | **$0.00** | 50 requests | $0.05 / request | Free trial so developers adopt it |
| **Pro** | **$9.99 / mo** | 5,000 requests | $0.005 / request | **Primary Driver** (100 subscribers = $1,000/mo) |
| **Ultra** | **$29.99 / mo** | 50,000 requests | $0.002 / request | For growing startups |

---

## Step 5: Connect Payouts (Where Your Money Goes)

1. In RapidAPI, go to **Provider Dashboard** $\rightarrow$ **Billing / Payouts**.
2. Select **PayPal** or **Bank Transfer (Stripe/Direct Deposit)**.
3. RapidAPI automatically collects subscription fees from developers every month and transfers your earnings directly to your account.
