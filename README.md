# Booking Anun — Online (Render)

`booking_anun.py`-এর Online ভার্সন। মূল ফাইল
`D:\pacc all server\booking_anun.py` অপরিবর্তিত আছে — এটা তার আলাদা কপি।

## Local থেকে কী কী বদলানো হয়েছে

- `PORT` এখন environment variable থেকে নেয় (`PORT` না থাকলে `9081`)।
- `0.0.0.0`-তে bind করে, তাই Render/হোস্টিং থেকে বাইরে ব্যবহারযোগ্য।
- `webbrowser` আর local token ফাইল নেই।
- একই সার্ভারে একাধিক ইউজার চলতে পারে: প্রতিটা ব্রাউজারকে `sid` cookie দেওয়া হয়,
  আর reservation/token state সেই cookie-র অধীনে আলাদা রাখা হয় (আগে global `RS_RES` ছিল)।
- `/api/save-token` এখন ফাইলে না লিখে শুধু ওই ব্রাউজার-সেশনের মেমোরিতে টোকেন রাখে।
- `/health` ও `/ping` endpoint আছে (Render health check-এর জন্য)।

## Local টেস্ট

```powershell
cd "D:\pacc all server\online booking"
$env:PORT="9181"
python booking_anun.py
```

তারপর ব্রাউজারে: `http://localhost:9181`

## Render-এ ডিপ্লয় (Free plan)

### উপায় ১ — Blueprint (`render.yaml`)

1. এই ফোল্ডারের ফাইলগুলো একটা GitHub repo-তে আপলোড করুন।
2. Render Dashboard → **New +** → **Blueprint**।
3. repo সিলেক্ট করুন। `render.yaml` পড়ে সার্ভিস তৈরি হবে।

### উপায় ২ — Manual Web Service

1. Render Dashboard → **New +** → **Web Service**।
2. repo সিলেক্ট করুন।
3. Settings:
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python booking_anun.py`
   - **Health Check Path:** `/health`
   - **Plan:** Free
4. (ঐচ্ছিক) Environment → `PYTHON_VERSION` = `3.12.6`
5. Deploy চাপুন।

`Procfile`-ও দেওয়া আছে, তাই Railway/Heroku-স্টাইল হোস্টেও `web: python booking_anun.py` কাজ করবে।

## গুরুত্বপূর্ণ নোট

- **Free plan ঘুমিয়ে পড়ে / restart হয়।** তখন সার্ভারের মেমোরি-সেশন ও সেভ করা
  token মুছে যায় — ইউজারকে আবার login/OTP করতে হবে। এটা স্বাভাবিক।
- প্রতিটা ব্রাউজার আলাদা `sid` পায়, তাই এক ইউজারের reservation/token অন্য
  ইউজারের সাথে মিশবে না।
- PACC API-তে login/OTP রিকোয়েস্ট এখন Render-এর সার্ভার IP থেকে যাবে। কোনো
  কারণে PACC ওই IP ব্লক করলে login/OTP fail করতে পারে — সেক্ষেত্রে হোস্টিং
  IP/region বদলাতে হতে পারে।
- একই ব্রাউজারে token localStorage-এ (key `ba_token`) থাকে, এবং সার্ভার-সেশনে
  `/api/save-token` দিয়ে আলাদাভাবে রাখা হয়। কোনো টোকেন disk-এ লেখা হয় না।
- এই ফোল্ডারের বাইরের মূল local app (`..\booking_anun.py`) এ পরিবর্তন করা হয়নি।
