import http.server
import urllib.request
import urllib.error
import urllib.parse
import os
import re
import secrets
import threading
import json
import time

API_BASE = "https://svp-international-api.pacc.sa"
PORT = int(os.environ.get("PORT", "9081"))
BIND_HOST = os.environ.get("HOST", "0.0.0.0")

HTML = r'''<!DOCTYPE html>
<html lang="bn">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Booking Anun — Center Finder</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: 'Segoe UI', Tahoma, sans-serif; margin: 0; padding: 24px; background: #0f172a; color: #e2e8f0; line-height: 1.55; }
  .container { max-width: 980px; margin: 0 auto; }
  h1 { color: #38bdf8; border-bottom: 2px solid #334155; padding-bottom: 10px; margin-top: 0; }
  h2 { color: #4ade80; margin-top: 24px; font-size: 17px; }
  .card { background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 22px 26px; margin-bottom: 18px; }
  .card.main { border: 3px solid #facc15; background: linear-gradient(180deg, #1e293b, #263245); box-shadow: 0 0 18px rgba(250,204,21,.3); }
  label { display: block; margin: 10px 0 4px; color: #94a3b8; font-size: 13px; }
  input, select, textarea { width: 100%; background: #0b1220; color: #e2e8f0; border: 1px solid #334155; border-radius: 6px; padding: 9px 12px; font-size: 14px; }
  input:focus, select:focus, textarea:focus { outline: none; border-color: #38bdf8; }
  .row { display: flex; gap: 12px; flex-wrap: wrap; }
  .row > div { flex: 1; min-width: 150px; }
  #rowMain { flex-wrap: nowrap; align-items: flex-end; }
  #rowMain > div { min-width: 0; }
  #rowMain label { line-height: 1.3; }
  .hl { background: #16223a; border: 2px solid #facc15; border-radius: 10px; padding: 10px 12px; box-shadow: 0 0 14px rgba(250,204,21,.25); }
  .hl-label { color: #111; background: #facc15; font-weight: 700; padding: 3px 9px; border-radius: 7px; box-shadow: 0 0 10px rgba(250,204,21,.4); }
  #occSearch::placeholder, #from::placeholder, #to::placeholder, #oneday::placeholder { color: #facc15; opacity: 1; font-weight: 600; }
  #langSel, #city { color: #facc15; font-weight: 600; }
  #langSel option, #city option { color: #111; background: #fff; }
  #cal-oneday, #cal-from, #cal-to { background: #0b1220; border: 1px solid #334155; border-radius: 8px; padding: 8px; margin-top: 6px; font-size: 13px; min-width: 210px; }
  .calhead { display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; color: #93c5fd; font-weight: 700; }
  .calhead button { background: #1e293b; color: #93c5fd; border: 1px solid #334155; border-radius: 6px; padding: 4px 10px; cursor: pointer; font-size: 13px; }
  .calhead button:hover { background: #334155; color: #e2e8f0; }
  .calgrid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; text-align: center; }
  .calgrid .wday { color: #64748b; font-size: 11px; cursor: default; padding: 4px 0; }
  .calgrid .day { padding: 6px 0; border-radius: 6px; cursor: pointer; }
  .calgrid .day:hover { background: #334155; }
  .calgrid .sel { background: #38bdf8; color: #082f49; font-weight: 700; }
  .calgrid .today { outline: 1px solid #4ade80; }
  #rowRange { align-items: flex-end; flex-wrap: nowrap; }
  #rowRange > div { min-width: 0; flex: 1; }
  #rowRange label { line-height: 1.3; }
  #rowRange [id^="cal-"] { min-width: 0; }
  .btn { background: #38bdf8; color: #082f49; border: none; padding: 10px 18px; border-radius: 6px; font-weight: 700; cursor: pointer; font-size: 14px; margin: 10px 6px 0 0; }
  .btn:hover { background: #7dd3fc; }
  .btn.green { background: #4ade80; color: #052e16; }
  .btn.green:hover { background: #86efac; }
  .btn.red { background: #f87171; color: #450a0a; }
  .btn.red:hover { background: #fca5a5; }
  .btn.small { padding: 6px 10px; font-size: 12px; }
  .warn { background: #451a03; border-left: 4px solid #fbbf24; padding: 10px 14px; border-radius: 6px; font-size: 13px; margin: 10px 0; }
  .info { background: #312e81; border-left: 4px solid #818cf8; padding: 10px 14px; border-radius: 6px; font-size: 13px; margin: 10px 0; }
  #status { background: #0b1220; border: 2px solid #38bdf8; border-radius: 10px; padding: 18px 20px; white-space: pre-wrap; word-break: break-word; font-size: 15px; max-height: 560px; overflow: auto; margin-top: 10px; box-shadow: 0 0 12px rgba(56,189,248,.2); }
  .rescard { margin-top: 12px; border: 2px solid #334155; border-left: 6px solid #38bdf8; border-radius: 12px; padding: 14px 18px; background: #0b1220; box-shadow: 0 0 10px rgba(56,189,248,.15); }
  .rescard.ktc { border-left-color: #4ade80; border-color: #166534; background: #0a1a10; box-shadow: 0 0 14px rgba(74,222,128,.35); }
  .rescard .sid { color: #93c5fd; word-break: break-all; font-size: 13px; font-family: monospace; }
  .rescard .ctr { margin-top: 6px; white-space: pre-wrap; word-break: break-word; font-size: 14px; color: #e2e8f0; }
  .msg { padding: 10px 14px; border-radius: 6px; margin-top: 12px; font-size: 14px; white-space: pre-wrap; word-break: break-all; }
  .msg.err { background: #7f1d1d; color: #fecaca; }
  .msg.ok { background: #14532d; color: #bbf7d0; }
  .dropbox { position: absolute; left: 0; right: 0; top: 100%; background: #1e293b; border: 1px solid #334155; border-radius: 6px; max-height: 230px; overflow: auto; z-index: 50; }
  .ditem { padding: 8px 12px; cursor: pointer; font-size: 13px; border-bottom: 1px solid #334155; }
  .ditem:hover { background: #0b1220; color: #38bdf8; }
  .passwrap { position: relative; }
  .passwrap input { padding-right: 44px; }
  .passwrap button { position: absolute; right: 4px; top: 50%; transform: translateY(-50%); background: none; border: none; cursor: pointer; font-size: 18px; padding: 6px; color: #94a3b8; }
  .passwrap button:hover { color: #e2e8f0; }
  .muted { color: #64748b; font-size: 12px; }
  .footer { margin-top: 24px; color: #64748b; font-size: 12px; border-top: 1px solid #334155; padding-top: 10px; }
</style>
</head>
<body>
<div class="container">

<h1>Booking Anun — Center Finder <span onclick="toggleTokenBox()" style="cursor:pointer">&amp;</span> Book</h1>

<style>
  .tabbar { display: flex; gap: 10px; margin: 4px 0 14px; flex-wrap: wrap; }
  .tabbtn { background: #1e293b; color: #93c5fd; border: 1px solid #334155; padding: 9px 18px; border-radius: 8px; font-weight: 700; cursor: pointer; font-size: 14px; }
  .tabbtn.active { background: #38bdf8; color: #082f49; border-color: #38bdf8; }
  .tabbtn:hover { background: #334155; color: #e2e8f0; }
</style>

<div class="tabbar">
  <button class="tabbtn active" data-tab="book">📦 Booking (পুরনো)</button>
  <button class="tabbtn" data-tab="resched">🔁 Reschedule</button>
</div>

<div id="tab-book">
<div class="info">
  যেভাবে কাজ করে: (১) token/lগইন দিন → (২) পেশা + শহর + তারিখ বসান → (৩) <b>🔎 Scan &amp; Map</b> চাপুন → সেটা প্রতিটা session-এ booking চেষ্টা করে <b>কোন session কোন center</b> সেটা দেখাবে → (৪) পছন্দের center-এর card-এ <b>📌 Book</b> চাপুন। বাকিগুলো ❌ Cancel করুন।
</div>

<h2>1) Token / Login</h2>
<div class="card">
  <div class="row">
    <div style="flex:3;display:none" id="tokenBox">
      <label>Token (Bearer eyJ...) — আছে থাকলে পেস্ট করুন</label>
      <input type="text" id="token" placeholder="Bearer eyJ..." style="font-family:monospace">
      <button class="btn" style="margin-top:6px" onclick="testTokenNow()">🔑 Token পরীক্ষা করো (এখানেই)</button>
    </div>
  </div>
  <div class="warn">Token না থাকলে নিচে email/password + OTP দিয়ে login করে token বের করুন।</div>

  <label>Email / login</label>
  <input type="email" id="email" autocomplete="username" placeholder="আপনার SVP অ্যাকাউন্টের email">
  <label>Password</label>
  <div class="passwrap">
    <input type="password" id="password" autocomplete="current-password" placeholder="আপনার password">
    <button type="button" id="togglePass" title="Password দেখুন/লুকান">👁</button>
  </div>
  <button class="btn green" id="sendOtp">OTP কোড পাঠান</button>
  <div id="res1"></div>
  <div id="step2" style="display:none">
    <label>OTP কোড (ইমেইলে চেক করুন)</label>
    <input type="text" id="otp" inputmode="numeric" autocomplete="one-time-code" placeholder="6 ডিজিটের কোড">
    <button class="btn" id="verifyOtp">যাচাই করুন</button>
    <button class="btn" onclick="saveToken()">💾 Token সেভ করুন</button>
    <div id="res2"></div>
  </div>
</div>

<h2>2) পেশা + শহর + তারিখ</h2>
  <div class="card main">
    <div class="row" id="rowMain">
      <div style="position:relative" class="hl">
        <label class="hl-label">পেশা (নাম লিখে সার্চ করুন, click করলে select)</label>
        <input type="text" id="occSearch" placeholder="যেমন: Load and Unload Worker" autocomplete="off" oninput="searchOcc()" onfocus="searchOcc()">
        <div id="occDrop" class="dropbox" style="display:none"></div>
        <input type="hidden" id="cat">
        <input type="hidden" id="occId">
      </div>
      <div class="hl">
        <label class="hl-label">ভাষা</label>
        <select id="langSel"><option value="">— ভাষা বাছুন —</option></select>
      </div>
      <div class="hl">
        <label class="hl-label">শহর (যে শহরের center খুঁজবেন)</label>
      <select id="city" onchange="fillCenterSel()">
        <option value="">সব শহর</option>
      </select>
    </div>
  </div>
  <div class="row" id="rowRange">
    <div>
      <label class="hl-label">একদিনের তারিখ (ক্যালেন্ডারে click করুন)</label>
      <input type="text" id="oneday" readonly placeholder="— তারিখ বাছুন —">
      <div id="cal-oneday"></div>
    </div>
    <div>
      <label class="hl-label">কোন তারিখ থেকে (scan all এর জন্য)</label>
      <input type="text" id="from" readonly placeholder="— তারিখ বাছুন —">
      <div id="cal-from"></div>
    </div>
    <div>
      <label class="hl-label">কোন তারিখ পর্যন্ত</label>
      <input type="text" id="to" readonly placeholder="— তারিখ বাছুন —">
      <div id="cal-to"></div>
    </div>
  </div>
  <button class="btn green" onclick="scanMap()">🔎 Scan &amp; Map — center দেখুন</button>
  <button class="btn green" onclick="scanMapAll()">📆 সব তারিখে Scan &amp; Map</button>
  <button class="btn" onclick="saveSettings()">💾 সেটিংস সেভ করুন</button>
  <button class="btn green" onclick="myReservations()">📋 আমার রিজার্ভেশন</button>
  <button class="btn" onclick="downloadTickets()">🎫 আমার appointment ticket download</button>
  <div class="info">এক category-তে একটার বেশি reservation নেওয়া যায় না। তাই <b>Scan &amp; Map</b> শুধু প্রথম session-টির center exact দেখাবে (ঐটাই booking হয়ে যাবে), বাকিগুলোয় city-ভিত্তিক সম্ভাব্য center দেখাবে। কোনো session-টা কোনে center-এ সেটা জানতে ঐটা দিয়ে পরপর চেষ্টা করতে হবে — না পছন্দ হলে ❌ Cancel দিয়ে আবার Scan চালান।</div>
</div>

<h2>ফলাফল</h2>
<div class="card">
  <div id="status">এখনো কিছু চালানো হয়নি।</div>
</div>

</div>

<div id="tab-resched" style="display:none">
  <div class="card">
    <h2 style="margin-top:0">Reschedule</h2>
    <iframe src="/reschedule?v=1" style="width:100%;height:1200px;border:1px solid #334155;border-radius:10px;background:#fff"></iframe>
  </div>
</div>

<div class="footer">
  শুধুমাত্র নিজের অ্যাকাউন্টের তথ্য দেখার জন্য। token কখনো কারো সাথে শেয়ার করবেন না। PACC/SVP-র সাথে এর কোনো অফিসিয়াল সম্পর্ক নেই।
</div>

</div>

<script>
const BASE = "/api/v1";
const $ = (id) => document.getElementById(id);
let catCache = null;
  let occHits = [];
  let occListCache = null; // PACC-এর সব occupation — /individual_labor_space/occupations (cache, refetch নয়)
  let centerCache = null; // {city: [{id, name, address}, ...]} built from /visitor_space/test_centers
let busy = false;
let PICK_BODY = null; // scan-এর সময় বাছাই করা occupation/language — card-এর "নতুন করে বানিয়ে Pay"-এ লাগে

function guardBusy() {
  if (busy) { out("⏳ একটি Scan/অপারেশন ইতিমধ্যে চলছে — এটি শেষ হওয়া পর্যন্ত অপেক্ষা করুন (double-click করলে ঠেকানো হয়)।"); return true; }
  busy = true;
  return false;
}

function todayStr() { const d = new Date(); const p = n => String(n).padStart(2, "0"); return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`; }

// location_link -> center name (API test_center NULL দেয়, তাই coordinate থেকে নাম বের করি)
// Nominatim যে জেলা দেয়, সেটা থেকে registered center-এর id মিলিয়ে আসল TTC নাম দেখাই।
// কোনো জেলা মিললে না, অথবা ঢাকার ২টি center আলাদা করা না গেলে কাঁচা জায়গার নাম দেখাই
// (ভুল TTC নাম দেখানোর চেয়ে জায়গার নাম দেখানো নিরাপদ)।
const DISTRICT_CENTER = {
  "রাজশাহী জেলা": 54, "বগুড়া জেলা": 107, "চাঁপাইনবাবগঞ্জ জেলা": 168, "পাবনা জেলা": 201,
  "জয়পুরহাট জেলা": 265, "খুলনা জেলা": 156, "যশোর জেলা": 171, "নড়াইল জেলা": 181,
  "ফরিদপুর জেলা": 166, "মাদারীপুর জেলা": 180, "পটুয়াখালী জেলা": 240, "কুমিল্লা জেলা": 62,
  "ব্রাহ্মণবাড়িয়া জেলা": 174, "নোয়াখালী জেলা": 203, "টাঙ্গাইল জেলা": 102,
  "গাজীপুর জেলা": 115, "কিশোরগঞ্জ জেলা": 220, "শরীয়তপুর জেলা": 221,
  "নীলফামারী জেলা": 68, "ময়মনসিংহ জেলা": 70, "সিলেট জেলা": 71, "কক্সবাজার জেলা": 296
};
const DISTRICT_CENTER_BASE = {};
for (const dk in DISTRICT_CENTER) DISTRICT_CENTER_BASE[dk.replace(/\s*জেলা$/, "")] = DISTRICT_CENTER[dk];
// ঢাকা জেলায় ২টি center: id 403 এর address "Khilkhet", id 45 এর address "Mirpur -2"
const DHAKA_CENTER = [[/খিলখেত/, 403], [/মিরপুর|সেনপাড়া|পল্টন/, 45]];

function pickCenterId(a) {
  const area = [a.suburb, a.quarter, a.city, a.town].filter(Boolean).join(" ");
  for (const d of [a.state_district, a.county, a.city, a.town]) {
    if (!d) continue;
    const base = String(d).replace(/\s*জেলা$/, "");
    if (DISTRICT_CENTER_BASE[base]) return DISTRICT_CENTER_BASE[base];
    if (base.indexOf("ঢাকা") === 0) {
      for (const p of DHAKA_CENTER) if (p[0].test(area)) return p[1];
    }
  }
  return 0;
}

function centerById(id) {
  if (!id || !centerCache) return null;
  for (const k of Object.keys(centerCache)) {
    for (const c of centerCache[k]) if (Number(c.id) === id) return c;
  }
  return null;
}

// ---- এলাকা-ভিত্তিক center শনাক্তকরণ ----
// আগের সমস্যা: শুধু "জেলার" নাম দেখে center-এর নাম বানানো হতো (pickCenterId)।
// খুলনা জেলায় Telegati-র KCTC ছাড়াও অন্য জায়গার center আছে, তাই Rajbandh/Dumuria
// বা একই জেলার অন্য যেকোনো জায়গার session ভুল করে "Khulna Technical Training
// Centre" দেখাতো। এখন:
//   (১) geocode-এর নির্দিষ্ট এলাকার নাম (suburb/quarter/town/city) registered center-এর
//       নাম/ঠিকানার সাথে মেলিয়ে নাম ঠিক করি (Teligati ~ Telegati হরফ-বদল সহ)।
//   (২) এলাকার নাম কোনো registered center-এ না মিললে আর নাম বানানো হয় না — জায়গার
//       নাম দেখিয়ে "registered list-এ নেই" সতর্কতা দেখানো হয় (ভুল নামের চেয়ে ভালো)।
//   (৩) জেলা-ম্যাপ শুধু তখনই ব্যবহার হয় যখন geocode-এ জেলার চেয়ে নির্দিষ্ট কোনো
//       এলাকা-নামই নেই — তখনটাও "সম্ভাব্য" হিসেবে চিহ্নিত করা হয়।
const AREA_FIELDS = ["suburb", "quarter", "village", "hamlet", "neighbourhood", "city_district", "town", "city", "locality"];
const CENTER_STOPWORDS = new Set(["technical", "training", "centre", "center", "institute", "professional", "national", "government", "bangladesh"]);

function normTok(s) { return String(s || "").toLowerCase().replace(/[^a-z0-9\u0980-\u09ff]+/g, " ").trim(); }

function areaTokens(a) {
  const out = [];
  for (const f of AREA_FIELDS) {
    const v = a && a[f];
    if (!v) continue;
    for (const t of normTok(v).split(" ")) if (t.length >= 4 && !CENTER_STOPWORDS.has(t)) out.push(t);
  }
  return [...new Set(out)];
}

// দুই শব্দের মধ্যে সর্বোচ্চ ১ হরফের পার্থক্য (Teligati ~ Telegati)
function withinOneEdit(x, y) {
  if (x === y) return true;
  const a = x.length <= y.length ? x : y, b = x.length <= y.length ? y : x;
  if (b.length - a.length > 1) return false;
  if (a.length >= 5 && (b.slice(0, 4) === a.slice(0, 4))) return true;
  let i = 0, j = 0, diff = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++diff > 1) return false;
    if (a.length === b.length) { i++; j++; } else if (a.length < b.length) { j++; } else { i++; }
  }
  return true;
}

function allCenters(map) {
  const out = [];
  for (const k of Object.keys(map || {})) for (const c of (map[k] || [])) out.push(c);
  return out;
}

// geocode-এর নির্দিষ্ট এলাকার নাম কোন registered center-এর নাম/ঠিকানায় আছে?
function matchCenterByArea(a, map) {
  const toks = areaTokens(a);
  if (!toks.length) return { hits: [], toks: toks };
  const hits = [];
  for (const c of allCenters(map)) {
    const ctoks = normTok((c.name || "") + " " + (c.address || "")).split(" ").filter(t => t.length >= 4 && !CENTER_STOPWORDS.has(t));
    if (toks.some(t => ctoks.some(u => withinOneEdit(t, u)))) hits.push(c);
  }
  return { hits: hits, toks: toks };
}

const geoCache = {};
async function geocodeAt(lat, lon, lang) {
  try {
    const r = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&zoom=14&addressdetails=1&accept-language=${lang}&lat=${lat}&lon=${lon}`);
    if (!r.ok) return null;
    return await r.json();
  } catch (e) { return null; }
}

async function resolveCenterFromLoc(loc) {
  const empty = { name: "", id: 0, map: loc || "", sure: false, place: "" };
  const m = /q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/.exec(loc || "");
  if (!m) return empty;
  const key = m[1] + "," + m[2];
  if (geoCache[key]) return geoCache[key];
  const seedH = seedCenterOfLive(loc);
  if (seedH) {
    const res = { name: seedH.name, id: Number(seedH.id) || 0, map: loc, sure: true, place: seedH.name, how: "seed" };
    geoCache[key] = res;
    return res;
  }
  // en: registered center-এর English ঠিকানার সাথে মেলানোর জন্য | bn: জেলা-ম্যাপ ফলব্যাকের জন্য
  const [en, bn] = await Promise.all([geocodeAt(m[1], m[2], "en"), geocodeAt(m[1], m[2], "bn")]);
  const ae = (en && en.address) || {};
  const ab = (bn && bn.address) || {};
  const place = [...new Set([ae.suburb, ae.quarter, ae.town, ae.city, ae.county, ae.state_district].filter(Boolean))].join(", ")
    || (en && en.display_name) || (bn && bn.display_name) || "";
  let res;
  const toks = areaTokens(ae);
  if (toks.length && centerCache) {
    const mm = matchCenterByArea(ae, centerCache);
    if (mm.hits.length === 1) {
      res = { name: mm.hits[0].name, id: Number(mm.hits[0].id) || 0, map: loc, sure: true, place: place, how: "area" };
    } else if (mm.hits.length > 1) {
      res = { name: "", id: 0, map: loc, sure: false, place: place, how: "multi", amb: mm.hits.map(c => `${c.name} (id ${c.id})`) };
    } else {
      res = { name: "", id: 0, map: loc, sure: false, place: place, how: "unregistered" };
    }
  } else {
    const c = centerById(pickCenterId(ab));
    res = { name: c ? c.name : place, id: c ? Number(c.id) : 0, map: loc, sure: !!c, place: place, how: c ? "district" : "none" };
  }
  if (!res.name) res.name = place || "(center name পাওয়া যায়নি)";
  geoCache[key] = res;
  return res;
}

const CAL_MONTHS = ["জানুয়ারি","ফেব্রুয়ারি","মার্চ","এপ্রিল","মে","জুন","জুলাই","আগস্ট","সেপ্টেম্বর","অক্টোবর","নভেম্বর","ডিসেম্বর"];
const CAL_WDAYS = ["র","সো","ম","বু","বৃ","শু","শ"];
const calMonths = { oneday: new Date(), from: new Date(), to: new Date() };

function renderCal(tid) {
  const cal = $("cal-" + tid);
  if (!cal) return;
  const cm = calMonths[tid] || new Date();
  const y = cm.getFullYear(), m = cm.getMonth();
  const first = new Date(y, m, 1).getDay();
  const days = new Date(y, m + 1, 0).getDate();
  const today = todayStr();
  const sel = $(tid).value;
  let h = `<div class="calhead"><button onclick="calNav('${tid}',-1)" title="আগের মাস">◀</button><span>${CAL_MONTHS[m]} ${y}</span><button onclick="calNav('${tid}',1)" title="পরের মাস">▶</button></div>`;
  h += `<div class="calgrid">` + CAL_WDAYS.map(w => `<div class="wday">${w}</div>`).join("");
  for (let i = 0; i < first; i++) h += `<div></div>`;
  for (let d = 1; d <= days; d++) {
    const ds = `${y}-${String(m + 1).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const cls = "day" + (ds === sel ? " sel" : "") + (ds === today ? " today" : "");
    h += `<div class="${cls}" onclick="pickCalDate('${tid}','${ds}')">${d}</div>`;
  }
  h += `</div>`;
  cal.innerHTML = h;
}

function calNav(tid, n) {
  const c = calMonths[tid] || new Date();
  calMonths[tid] = new Date(c.getFullYear(), c.getMonth() + n, 1);
  renderCal(tid);
}

function pickCalDate(tid, ds) {
  $(tid).value = ds;
  renderCal(tid);
  if (tid === "oneday") fillTimeSel();
}

function loadSettings() {
  try {
    const t = localStorage.getItem("ba_token");
    if (t) $("token").value = t;
    const s = JSON.parse(localStorage.getItem("ba_settings") || "{}");
      if (s.cat) $("cat").value = s.cat;
      if (s.occId) $("occId").value = s.occId;
      if (s.lang) $("langSel").value = s.lang;
      if (s.oneday) $("oneday").value = s.oneday;
      if (s.city) $("city").value = s.city;
    if (s.from) $("from").value = s.from;
    if (s.to) $("to").value = s.to;
    if (s.occName) $("occSearch").value = s.occName;
  } catch (e) {}
  if (!$("from").value) $("from").value = todayStr();
  if (!$("to").value) $("to").value = todayStr();
}
loadSettings();
showCatName();
populateCitySelect();
renderCal("oneday");
renderCal("from");
renderCal("to");
fillCenterSel();
fillTimeSel();

$("token").addEventListener("input", function () { populateCitySelect(); prefetchOcc($("token").value.trim()); });

function populateCitySelect() {
  const t = $("token").value.trim();
  if (!t) return;
  loadCenters(t).then(fillCitySelect).catch(() => {});
}

function toggleTokenBox() {
  const b = $("tokenBox");
  if (!b) return;
  b.style.display = (b.style.display === "none") ? "" : "none";
}

function saveToken() {
  try { localStorage.setItem("ba_token", $("token").value.trim()); out("💾 Token সেভ হয়েছে (এই পেজের localStorage-এ)।"); }
  catch (e) { out("⚠️ সেভ হয়নি: " + e.message); }
  populateCitySelect();
}

function saveSettings() {
  try {
    localStorage.setItem("ba_token", $("token").value.trim());
    localStorage.setItem("ba_settings", JSON.stringify({
      cat: $("cat").value, occId: $("occId").value, lang: $("langSel").value, oneday: $("oneday").value, city: $("city").value, from: $("from").value,
      to: $("to").value, occName: $("occSearch").value
    }));
    out("💾 সেভ হয়েছে।");
  } catch (e) { out("⚠️ সেভ হয়নি: " + e.message); }
}

function getToken() {
  const t = $("token").value.trim();
  if (!t) { out("❌ আগে token পেস্ট করুন (বা login করে ACCESS বের করুন)।"); return null; }
  return t;
}

async function testTokenNow() {
  const t = ($("token").value || "").trim();
  if (!t) { out("❌ আগে উপরের ঘরে token paste করুন।"); return; }
  out("⏳ token যাচাই করছি...");
  try {
    const r = await api("/individual_labor_space/occupations?per_page=1", t);
    if (r.status === 200) {
      const s = await apiPost("/api/save-token", { token: t });
      out(s.data && s.data.ok
        ? `✅ token ঠিক আছে! (${s.data.chars} অক্ষর) এই ব্রাউজার-সেশনে সেভ হয়েছে — এখন Scan করতে পারেন।`
        : "✅ token ঠিক আছে! এখন Scan করতে পারেন।");
    }
    else if (r.status === 401) out("❌ 401 — এই লেখাটা API স্বীকার করছে না (" + JSON.stringify(r.data || {}).slice(0, 140) + ")\nঅ্যাপে লগইন করে ঐক্ষুনি ওখান থেকে কপি করুন — চ্যাট/স্ক্রিনশটে লেখা বদলে যায়।");
    else out("⚠️ HTTP " + r.status + ": " + JSON.stringify(r.data || {}).slice(0, 160));
  } catch (e) { out("❌ যাচাই করা যায়নি: " + e); }
}

function out(msg) { const s = $("status"); s.textContent = msg; s.scrollTop = s.scrollHeight; }
function appendOut(msg) { const s = $("status"); s.textContent += msg; s.scrollTop = s.scrollHeight; }

async function api(path, token, opts) {
  try {
    const opt = { method: "GET", headers: { Authorization: token, Accept: "application/json" } };
    if (opts) {
      if (opts.method) opt.method = opts.method;
      if (opts.body !== undefined) opt.body = opts.body;
      if (opts.headers) Object.assign(opt.headers, opts.headers);
    }
    const r = await fetch(BASE + path, opt);
    const text = await r.text();
    let data = {};
    try { data = text ? JSON.parse(text) : {}; } catch (e) {}
    return { status: r.status, data };
  } catch (e) {
    return { status: 0, data: { error: "নেটওয়ার্ক/CORS সমস্যা: " + e.message } };
  }
}

function catName(cat) {
  if (!catCache) return Promise.resolve(String(cat || ""));
  const c = (catCache.categories || []).find(x => String(x.id) === String(cat));
  return Promise.resolve(c ? (c.english_name || c.arabic_name || c.name || "?") : String(cat));
}

  async function loadCenters(token) {
  if (centerCache) return centerCache;
  const r = await api("/visitor_space/test_centers?country_id=78&per_page=1000", token);
  const r2 = await api("/visitor_space/test_centers?country_id=78&per_page=1000&page=2", token);
  const arr = ((r.data && r.data.test_centers) || []).concat((r2.data && r2.data.test_centers) || []);
  const map = {};
  for (const c of arr) {
    const city = (c.city || "?").trim();
    if (!map[city]) map[city] = [];
    map[city].push({ id: c.id, name: c.name || c.test_center_name || "?", address: c.address || c.test_center_address || "" });
  }
  if (arr.length) centerCache = map;
  return map;
}

function cityCentersLabel(city, map) {
  const cs = (city && map && map[city]) || [];
  if (!cs.length) return "";
  return cs.map(c => `${c.name} (id ${c.id})`).join(", ");
}

const SEED_GEO = {
  "54":[24.391736,88.605536,"Rajshahi Technical Training Centre"],
  "107":[24.855195,89.356662,"Bogura Technical Training Centre"],
  "168":[24.603833,88.253232,"Chapainawabganj Technical Training Centre"],
  "201":[24.007903,89.258467,"Pabna Technical Training Centre"],
  "166":[23.587473,89.814038,"Faridpur Technical Training Centre"],
  "180":[23.1792,90.166,"Madaripur Technical Training Centre"],
  "240":[22.363321,90.32905,"Patuakhali Technical Training Centre"],
  "296":[21.46322,92.101943,"Ramu Technical Training Centre"],
  "174":[23.894463,91.159672,"Brahmanbaria Technical Training Centre"],
  "203":[22.899612,91.099246,"Noakhali Technical Training Centre"],
  "62":[23.4281,91.1366,"Cumilla Technical Training Centre"],
  "221":[23.1812,90.3657,"Shariatpur Technical Training Centre"],
  "45":[23.803,90.3593,"Bangladesh German TTC"],
  "403":[23.8458,90.4206,"Arkan Al-Taameer for professional classification - Dhaka"],
  "181":[22.7911,89.4537,"Narail Technical Training Centre"],
  "156":[22.8974,89.4967,"Khulna Technical Training Centre"],
  "171":[23.1568,89.2214,"Jashore Technical Training Centre"],
  "70":[24.7357,90.4067,"Mymensingh Technical Training Centre"],
  "68":[25.9242,88.8384,"Nilphamari Technical Training Centre"],
  "71":[24.8753,91.8906,"Sylhet Technical Training Centre"]
};
function geoOfLive(link) {
  const m = (link || "").match(/q=(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/);
  if (!m) return null;
  return { lat: parseFloat(m[1]), lon: parseFloat(m[2]) };
}
function distKm(la1, lo1, la2, lo2) {
  const R = 6371;
  const dLa = (la2 - la1) * Math.PI / 180, dLo = (lo2 - lo1) * Math.PI / 180;
  const a = Math.sin(dLa / 2) * Math.sin(dLa / 2)
    + Math.cos(la1 * Math.PI / 180) * Math.cos(la2 * Math.PI / 180)
    * Math.sin(dLo / 2) * Math.sin(dLo / 2);
  return 2 * R * Math.asin(Math.sqrt(a));
}
function identifySeedLive(lat, lon) {
  if (lat == null || lon == null) return null;
  let best = null, bd = 2.0;
  for (const id in SEED_GEO) {
    const e = SEED_GEO[id];
    const d = distKm(lat, lon, e[0], e[1]);
    if (d <= bd && (!best || d < best.d)) { best = { id: id, name: e[2], d: d }; bd = d; }
  }
  return best;
}
function seedCenterOfLive(link) {
  const g = geoOfLive(link);
  return g ? identifySeedLive(g.lat, g.lon) : null;
}
function timeOkLive(start) {
  if (!start || start.length < 16) return { ok: true, why: "সময় API-তে নেই" };
  const hh = parseInt(start.slice(11, 13), 10), mm = parseInt(start.slice(14, 16), 10);
  const mins = hh * 60 + mm;
  const hm = (hh < 10 ? "0" : "") + hh + ":" + (mm < 10 ? "0" : "") + mm;
  const tmode = $("tmLive") ? $("tmLive").value : "সব সময়";
  const tval = $("tvLive") ? $("tvLive").value.trim() : "";
  if (tmode === "সব সময়") return { ok: true, why: hm };
  if (tmode === "সকাল (১২:০০ আগে)")
    return { ok: mins < 720, why: hm + (mins < 720 ? " সকাল ✅" : " সকাল নয়") };
  if (tmode === "দুপুর (১২:০০-১৬:৩০)")
    return { ok: mins >= 720 && mins <= 990, why: hm + (mins >= 720 && mins <= 990 ? " দুপুর ✅" : " দুপুরের বাইরে") };
  if (tmode === "২টার পরে/পরে-ও")
    return { ok: mins >= 720, why: hm + (mins >= 720 ? " ২টার পরে ✅" : " ২টার আগে") };
  if (tmode === "নির্দিষ্ট সময়") {
    const m = (tval || "").match(/^(\d{1,2}):(\d{2})$/);
    if (!m) return { ok: false, why: "সময় লিখুন (যেমন 11:00)" };
    const want = parseInt(m[1], 10) * 60 + parseInt(m[2], 10);
    return { ok: mins === want, why: hm + (mins === want ? " মিলেছে ✅" : " চাওয়া " + tval) };
  }
  return { ok: true, why: hm };
}
function timeFilterLive(all) {
  const tmode = $("tmLive") ? $("tmLive").value : "সব সময়";
  const tval = $("tvLive") ? $("tvLive").value.trim() : "";
  if (tmode === "নির্দিষ্ট সময়" && !(tval || "").match(/^\d{1,2}:\d{2}$/))
    return { list: all.map(s => ({ s, why: "" })), skipped: 0 };
  let skipped = 0;
  const list = [];
  for (const s of all) {
    const t = timeOkLive(s.start_date_in_tc_time_zone || s.start_at_in_tc_time_zone || "");
    if (t.ok) list.push({ s, why: t.why });
    else skipped++;
  }
  return { list, skipped };
}

function fillCitySelect(cmap) {
  const sel = $("city");
  if (!sel) return;
  const saved = (() => { try { return (JSON.parse(localStorage.getItem("ba_settings") || "{}").city || "").trim(); } catch (e) { return ""; } })();
  const cur = sel.value || saved;
  const cities = Object.keys(cmap || {}).filter(Boolean).sort((a, b) => a.localeCompare(b, "bn"));
  sel.innerHTML = `<option value="">সব শহর</option>` + cities.map(c => `<option value="${c}">${c}</option>`).join("");
  if (cur && cities.includes(cur)) sel.value = cur; else sel.value = "";
  fillCenterSel();
}

function showCatName() {
  const apply = () => catName($("cat").value).then(n => { if (!$("occSearch").value) $("occSearch").value = n; });
  if (!catCache) {
    fetch(BASE + `/visitor_space/categories`)
      .then(r => r.json())
      .then(d => { catCache = d; apply(); })
      .catch(() => apply());
  } else apply();
}

async function fetchOccList(token) {
  if (occListCache && occListCache.length) return occListCache;
  const r = await api(`/individual_labor_space/occupations?country_id=78&per_page=1000`, token);
  const arr = (r.data && r.data.occupations) || [];
  if (arr.length) occListCache = arr;
  return arr;
}

function prefetchOcc(token) {
  if (!token) return;
  if (occListCache && occListCache.length) return;
  fetchOccList(token).catch(() => {});
}

function occCatLabel(o) {
  const cat = (o && o.category) || {};
  return String(cat.id || "");
}

async function searchOcc() {
  const box = $("occDrop");
  const q = $("occSearch").value.trim().toLowerCase();
  const token = $("token").value.trim();
  if (!token) {
    box.innerHTML = `<div class="ditem muted">আগে উপরে Token দিন (login/পেস্ট), তারপর occupation সার্চ হবে</div>`;
    box.style.display = "block";
    return;
  }
  if (!occListCache || !occListCache.length) {
    try { await fetchOccList(token); }
    catch (e) { box.innerHTML = `<div class="ditem muted">occupation লোড ব্যর্থ</div>`; box.style.display = "block"; return; }
    searchOcc();
    return;
  }
  const all = occListCache.filter(o => o.active !== false);
  const list = all.filter(o => !q || (o.name || o.english_name || o.arabic_name || "").toLowerCase().includes(q)).slice(0, 30);
  if (!list.length) { box.innerHTML = `<div class="ditem muted">কিছু পাওয়া যায়নি</div>`; box.style.display = "block"; return; }
  occHits = list;
  box.innerHTML = list.map((o, i) =>
    `<div class="ditem" onclick="pickOccHit(${i})">${o.name || o.english_name || o.arabic_name || ("occ " + o.occupation_id)} <span class="muted">(${occCatLabel(o)})</span></div>`
  ).join("");
  box.style.display = "block";
}

function pickOccHit(i) {
  const o = occHits[i];
  if (!o) return;
  selectOcc(o);
}

function selectOcc(o) {
  const cat = (o && o.category) || {};
  $("cat").value = cat.id || "";
  $("occId").value = o.occupation_id || o.id || "";
  $("occSearch").value = o.name || o.english_name || o.arabic_name || ("occ " + (o.occupation_id || ""));
  $("occDrop").style.display = "none";
  syncLangFromOcc(o);
}

function syncLangFromOcc(o) {
  const codes = (o && o.category && o.category.prometric_codes) || [];
  const sel = $("langSel");
  if (!codes.length) { sel.innerHTML = `<option value="">ভাষা code নেই</option>`; return; }
  const saved = (() => { try { return (JSON.parse(localStorage.getItem("ba_settings") || "{}").lang || ""); } catch (e) { return ""; } })();
  sel.innerHTML = `<option value="">— ভাষা বাছুন —</option>`
    + codes.map(c => `<option value="${c.code}">${c.english_name || c.arabic_name} — ${c.code}</option>`).join("");
  const bengali = codes.find(c => /LOABB|Bengali|Bangla|bangla/i.test((c.code || "") + (c.english_name || "") + (c.arabic_name || "")));
  const preferred = (saved && codes.some(c => c.code === saved)) ? saved : (bengali ? bengali.code : (codes[0] ? codes[0].code : ""));
  sel.value = preferred;
}

document.addEventListener("click", function (e) {
  const box = $("occDrop");
  if (box && box.style.display !== "none" && e.target.id !== "occSearch") box.style.display = "none";
});

document.querySelectorAll(".tabbtn").forEach(function (b) {
  b.addEventListener("click", function () {
    document.querySelectorAll(".tabbtn").forEach(function (x) { x.classList.remove("active"); });
    b.classList.add("active");
    const t = b.getAttribute("data-tab");
    document.getElementById("tab-book").style.display = (t === "book") ? "" : "none";
    document.getElementById("tab-resched").style.display = (t === "resched") ? "" : "none";
  });
});

function parseWait(msg) {
  if (!/minute/i.test(msg || "")) return 0;
  const m = msg.match(/(\d+)\s*minute/);
  return m ? parseInt(m[1]) + 1 : 1;
}

function explainErr(res) {
  const err = JSON.stringify(res && (res.errors || res));
  if (/already has a reservation/i.test(err)) {
    return "আপনার এই category-তে আগে থেকেই একটা reservation আছে — একই category-তে নতুন booking নেওয়া যাবে না। আগেরটা ❌ Cancel করে আবার চেষ্টা করুন।";
  }
  return err.slice(0, 200);
}

async function pickBookingParts(token) {
  const cat = $("cat").value || 159;
  if ($("occId").value) {
    const o = (occListCache || []).find(x => String(x.occupation_id) === String($("occId").value));
    if (o) {
      const codes = (o.category && o.category.prometric_codes) || [];
      const boxLang = $("langSel").value;
      if (boxLang) {
        return {
          body: {
            exam_session_id: null,
            occupation_id: o.occupation_id,
            language_code: boxLang,
            site_id: null, site_city: null, hold_id: null,
            duration: null, start_at: null, methodology: "in_person"
          },
          occObj: o, lang: { code: boxLang }
        };
      }
      const bengali = codes.find(c => /LOABB|Bengali|Bangla|bangla/i.test((c.code || "") + (c.english_name || "") + (c.arabic_name || "")));
      const langOptions = codes.map((c, i) => `${i + 1}) ${c.english_name || c.arabic_name} — ${c.code}`).join("\n");
      const langPick = prompt("ভাষা বাছুন:\n" + langOptions, bengali ? String(codes.indexOf(bengali) + 1) : "1");
      if (langPick === null) return { error: "বাতিল" };
      const lang = codes[(parseInt(langPick) || 1) - 1];
      if (!lang) return { error: "❌ ভুল ভাষা নম্বর।" };
      return {
        body: {
          exam_session_id: null,
          occupation_id: o.occupation_id,
          language_code: lang.code,
          site_id: null, site_city: null, hold_id: null,
          duration: null, start_at: null, methodology: "in_person"
        },
        occObj: o, lang
      };
    }
  }
  const occ = await api(`/individual_labor_space/occupations?country_id=78&per_page=1000`, token);
  const list = ((occ.data && occ.data.occupations) || []).filter(o => o.category && String(o.category.id) === String(cat) && o.active !== false);
  if (!list.length) return { error: "❌ category-র occupation পাওয়া যায়নি।\n" + JSON.stringify(occ.data, null, 2) };
  const occOptions = list.map((o, i) => `${i + 1}) ${o.name || o.english_name || o.arabic_name || ("occ " + o.occupation_id)} (id ${o.occupation_id})`).join("\n");
  const savedOcc = (() => { try { return (JSON.parse(localStorage.getItem("ba_settings") || "{}").occName || "").toLowerCase(); } catch (e) { return ""; } })();
  const savedIdx = list.findIndex(o => {
    const n = (o.name || o.english_name || o.arabic_name || "").toLowerCase();
    return savedOcc && n && n.includes(savedOcc) || savedOcc && savedOcc.includes(n);
  });
  const defaultOcc = savedIdx >= 0 ? String(savedIdx + 1) : (list.findIndex(o => /load.*unload|unload.*load/i.test(o.name || o.english_name || "")) + 1);
  const occPick = prompt("অকুপেশন বাছুন (আপনার registered occupation):\n" + occOptions, String(defaultOcc || 1));
  if (occPick === null) return { error: "বাতিল" };
  const occObj = list[(parseInt(occPick) || 1) - 1];
  if (!occObj) return { error: "❌ ভুল নম্বর।" };
  const codes = (occObj.category && occObj.category.prometric_codes) || [];
  if (!codes.length) return { error: "❌ ভাষা code পাওয়া যায়নি।" };
  const bengali = codes.find(c => /LOABB|Bengali|Bangla|bangla/i.test((c.code || "") + (c.english_name || "") + (c.arabic_name || "")));
  const langOptions = codes.map((c, i) => `${i + 1}) ${c.english_name || c.arabic_name} — ${c.code}`).join("\n");
  const langPick = prompt("ভাষা বাছুন (1 = বাংলা):\n" + langOptions, bengali ? String(codes.indexOf(bengali) + 1) : "1");
  if (langPick === null) return { error: "বাতিল" };
  const lang = codes[(parseInt(langPick) || 1) - 1];
  if (!lang) return { error: "❌ ভুল ভাষা নম্বর।" };
  return {
    body: {
      exam_session_id: null,
      occupation_id: occObj.occupation_id,
      language_code: lang.code,
      site_id: null, site_city: null, hold_id: null,
      duration: null, start_at: null, methodology: "in_person"
    },
    occObj, lang
  };
}

async function scanMap() {
  const token = getToken(); if (!token) return;
  if (guardBusy()) return;
  try {
    const picked = await pickBookingParts(token);
    if (!picked || picked.error) { if (picked) out(picked.error); return; }
  const date = $("oneday").value || $("from").value || todayStr();
  const city = $("city").value.trim();
  PICK_BODY = picked.body;
  const catLabel = await catName($("cat").value || 159);

  out(`⏳ ${date} — ${city || "সব শহর"} — session আনছি...`);
  const sess = await api(`/individual_labor_space/exam_sessions?category_id=${$("cat").value || 159}&exam_date=${date}&available_seats=greater_than::0&per_page=1000`, token);
  if (sess.status === 401) { out("❌ 401 — token ভুল/মেয়াদ শেষ।"); return; }
  const all = (sess.data && sess.data.exam_sessions) || [];
  const cf = (city || "").toLowerCase();
  const sessions0 = all.filter(s => !cf || (s.test_center?.city || "").toLowerCase() === cf);

  const tf = timeFilterLive(sessions0);
  const sessions = tf.list.map(x => x.s);

  if (!sessions.length) {
    if (cf) {
      const avail = [...new Set(all.map(s => (s.test_center?.city || "").trim()).filter(Boolean))].sort();
      out(`❌ ${date} — «${city}»-তে session পাওয়া যায়নি। ঐ তারিখে session আছে: ${avail.length ? avail.join(", ") : "না"}\n${avail.some(a => a === city) ? "city-র নাম হুবহু মেলেনি — dropdown-এ বাছাই করা বদলে নিচের সুবিধা দেখুন।" : "ঐ শহরে (এই category-এর) session নেই — অন্য শহর/তারিখ বাছুন।"}`);
    } else {
      out(`❌ ${date} — মোট ${all.length}টা session, কিন্তু সময়-নিয়ম মিলিয়ে কিছু নেই।`);
    }
    return;
  }
  out(`✅ ${sessions.length}টা session পেয়েছি (সময়-নিয়মে বাদ পড়েছে ${tf.skipped}টা) — center list আনছি...`);
  const cmap = await loadCenters(token);
  out(`✅ ${sessions.length}টা session — প্রতিটায় booking চেষ্টা করে center confirm করছি...\n\n(⚠️ প্রতিটায় reservation তৈরি হবে; পছন্দ না হলে পরে ❌ Cancel করুন।)`);

  let html = `<b>${catLabel} — ${date} — ${sessions.length}টা session-এর center</b><br><span class="muted">City: ${city || "সব"}</span>`;
  for (let i = 0; i < sessions.length; i++) {
    const s = sessions[i];
    const scity = (s.test_center?.city || "?").trim();
    const poss = cityCentersLabel(scity, cmap);
    appendOut(`\n[${i + 1}/${sessions.length}] ${String(s.id).slice(0, 20)}… চেক করছি...`);
    const body = { ...picked.body, exam_session_id: s.id };
    const r = await api("/individual_labor_space/exam_reservations", token, {
      method: "POST", body: JSON.stringify(body), headers: { "Content-Type": "application/json" }
    });
    if (r.status === 401) { out("❌ 401 — token শেষ।"); return; }
    const res = r.data;
    const sess = res && (res.exam_session || {});
    const loc = (sess && sess.location_link) || "";
    const rid = res && (res.id || (res.reservation && res.reservation.id));
    const idJson = JSON.stringify(s.id);
    const paid = (res && (res.paid ?? (res.reservation && res.reservation.paid)));
    if (r.status === 200 && sess) {
      const g = loc ? await resolveCenterFromLoc(loc) : { name: "", map: "" };
      const cname = g.name || "(center name পাওয়া যায়নি)";
      appendOut(`\n   ✅ ${cname}`);
      // unpaid reservation সঙ্গে সঙ্গে expire হয়ে যায়, তাই অটো-পay চালু থাকলে এখনই করে দেওয়া হয়
      let paidNow = null;
      if (rid && $("autopay") && $("autopay").checked) {
        appendOut(`\n   ⚡ credit-এ pay করছি (${rid})...`);
        const pr = await payCredit(rid, token);
        paidNow = (pr.status === 200);
        appendOut(paidNow
          ? `   ✅ PAID! reservation ${rid} — expire হবে না।`
          : `   ⚠️ pay হয়নি (HTTP ${pr.status}): ${JSON.stringify(pr.data || {}).slice(0, 200)}`);
      }
      const paidFlag = paid || paidNow;
      if (sess) noteSlot(cname, sess.start_at_in_tc_time_zone, date);
      html += `<div class="rescard">`
        + `<div class="sid" style="display:none">${s.id}</div>`
        + `<div class="ctr"><b>${cname}</b>`
        + (loc ? `\n🗺️ <a href="${loc}" target="_blank" rel="noopener" style="color:#38bdf8">Google Maps-এ location খুলুন</a>` : "")
        + (sess && sess.start_at_in_tc_time_zone ? `\n📅 ${sess.start_at_in_tc_time_zone} — সিট ${sess.available_seats ?? "?"}` : "")
        + (sess && sess.verification_code ? `\n🔑 code ${sess.verification_code}` : "")
        + (rid ? `\n🎫 reservation id: ${rid}${paidFlag ? " (paid)" : " (unpaid)"}` : "")
        + `</div><div style="margin-top:8px">`
        + (rid && !paidFlag ? `<button class="btn green" id="pb_${rid}" style="margin:4px 6px 0 0;padding:10px 18px;font-size:15px;font-weight:700" onclick='freePay(${JSON.stringify(rid)})'>⚡ এখনই PAY করুন</button><span class="cd" id="cd_${rid}" data-exp="${Date.now() + 90000}" style="font-size:13px;color:#fbbf24;margin-left:6px"></span>` : "")
        + (rid && paidFlag ? `<b style="color:#22c55e;font-size:15px">✅ PAID</b>` : "")
        + `<button class="btn green" style="margin:4px 6px 0 0;padding:8px 16px" onclick='bookIt(${JSON.stringify(s.id)}, ${JSON.stringify(rid || "")})'>📌 Book এটা</button>`
        + `<button class="btn" style="margin:4px 6px 0 0;padding:8px 16px" onclick='claimAndPay(${JSON.stringify(date)}, ${JSON.stringify($("cat").value || 159)}, ${i}, ${JSON.stringify((sess && sess.start_at_in_tc_time_zone) || "")}, ${JSON.stringify((sess && sess.verification_code) || "")}, ${JSON.stringify(rid || "")})'>⚡ এটাই নিন + Pay</button>`
        + (rid ? `<button class="btn red" style="margin:4px 6px 0 0;padding:8px 16px" onclick='cancelOne(${JSON.stringify(rid)})'>❌ Cancel</button>` : "")
        + `</div></div>`;
    } else {
      const msg = JSON.stringify(res && (res.errors || res)).slice(0, 200);
      const wait = (r.status === 422) ? parseWait(msg) : 0;
      if (wait) {
        appendOut(`\n   ⏳ cooldown ${wait} মিনিট — বাকিগুলো বাদ।`);
        html += `<div class="info">⏳ ${wait} মিনিট cooldown — পরে আবার চালান।</div>`;
        break;
      }
      const already = /already has a reservation/i.test(msg);
      if (already) {
        appendOut(`\n   ⚠️ আগে থেকে reservation আছে (আগের booking)।`);
                const possFmt = (poss || "").replace(/(Khulna Technical Training Centre\s*\(id 156\))/, "🎯 $1");
        html += `<div class="rescard">`
          + `<div class="sid" style="display:none">${s.id}</div>`
          + `<div class="ctr">🏙️ ${scity}${possFmt ? `\n<b>সম্ভাব্য center:</b> ${possFmt}` : ""}`
          + `</div><div style="margin-top:8px">`
          + `<span class="muted">Booking নেওয়া যাবে না — আগেরটা ❌ Cancel করুন।</span>`

          + `</div></div>`;
      } else {
        appendOut(`\n   ❌ HTTP ${r.status}: ${explainErr(res)}`);
      }
    }
    await new Promise(x => setTimeout(x, 1200));
  }
  html += `<div class="info" style="margin-top:12px">মনে রাখবেন: প্রতিটা booking-এর জন্য reservation তৈরি হয়। যেটা <b>রাখতে</b> চান সেটার card-এ <b>📌 Book</b>, আর না-চাওয়াগুলো <b>❌ Cancel</b> করুন (যাতে বেশি জমা না হয়)। unpaid reservation অল্প সময়ে expire হয়ে যায়।</div>`;
  $("status").innerHTML = html;
  } catch (e) { out("❌ ব্যতিক্রম: " + (e && e.message)); }
  finally { busy = false; }
}

async function scanMapAll() {
  const token = getToken(); if (!token) return;
  if (guardBusy()) return;
  try {
    const picked = await pickBookingParts(token);
    if (!picked || picked.error) { if (picked) out(picked.error); return; }
  const from = $("from").value || todayStr();
  const to = $("to").value || from;
  const city = $("city").value.trim();
  const cat = $("cat").value || 159;
  const catLabel = await catName(cat);

  out(`⏳ available_dates আনছি (${from} → ${to})...`);
  const dates = await api(`/individual_labor_space/exam_sessions/available_dates?category_id=${cat}&start_at_date_from=${from}&available_seats=greater_than::0&status=scheduled&per_page=1000`, token);
  if (dates.status === 401) { out("❌ 401 — token শেষ।"); return; }
  const list = (dates.data.available_dates || []).map(d => d.start_date_in_tc_time_zone).filter(d => d >= from && d <= to);
  const uniq = [...new Set(list)].sort();
  if (!uniq.length) { out("❌ কোনো তারিখ পাওয়া যায়নি।\n" + JSON.stringify(dates.data, null, 2).slice(0, 800)); return; }

  out(`✅ ${uniq.length}টা তারিখ — center list আনছি...`);
  const cmap = await loadCenters(token);
  out(`✅ ${uniq.length}টা তারিখ — শহর ${city || "সব"} + category ${cat} — Scan শুরু...`);
  let html = `<b>${catLabel} — ${uniq.length}টা তারিখে scan</b>`;
  PICK_BODY = picked.body;
  for (let di = 0; di < uniq.length; di++) {
    const date = uniq[di];
    appendOut(`\n\n📅 ${date} — session আনছি...`);
    const sess = await api(`/individual_labor_space/exam_sessions?category_id=${cat}&exam_date=${date}&available_seats=greater_than::0&per_page=1000`, token);
    const all = (sess.data && sess.data.exam_sessions) || [];
    const cf = (city || "").toLowerCase();
    const sessions0 = all.filter(s => !cf || (s.test_center?.city || "").toLowerCase() === cf);
    const tf = timeFilterLive(sessions0);
    const sessions = tf.list.map(x => x.s);
    html += `<div style="margin-top:14px"><b>📅 ${date} — ${sessions.length}টা session${tf.skipped ? ` (সময়-নিয়মে বাদ ${tf.skipped})` : ""}</b></div>`;
    if (!sessions.length) { appendOut(`   (কোনো session নেই / সময়-নিয়মে বাদ)`); continue; }
    for (let i = 0; i < sessions.length; i++) {
      const s = sessions[i];
      const fullIdx = all.indexOf(s); // শহর-ফিল্টারের পরের index নয় — পুরো list-এর index দরকার
      const scity = (s.test_center?.city || "?").trim();
      const poss = cityCentersLabel(scity, cmap);
      appendOut(`\n   [${i + 1}/${sessions.length}] চেক করছি...`);
      const body = { ...picked.body, exam_session_id: s.id };
      const r = await api("/individual_labor_space/exam_reservations", token, {
        method: "POST", body: JSON.stringify(body), headers: { "Content-Type": "application/json" }
      });
      if (r.status === 401) { out("❌ 401 — token শেষ।"); return; }
      const res = r.data;
      const sess = res && (res.exam_session || {});
      const loc = (sess && sess.location_link) || "";
      const rid = res && (res.id || (res.reservation && res.reservation.id));
      const idJson = JSON.stringify(s.id);
      const paid = (res && (res.paid ?? (res.reservation && res.reservation.paid)));
      if (r.status === 200 && sess) {
        const g = loc ? await resolveCenterFromLoc(loc) : { name: "", map: "" };
        const cname = g.name || "(center name পাওয়া যায়নি)";
        appendOut(`\n   ✅ ${cname}`);
      // unpaid reservation সঙ্গে সঙ্গে expire হয়ে যায়, তাই অটো-পay চালু থাকলে এখনই করে দেওয়া হয়
      let paidNow = null;
      if (rid && $("autopay") && $("autopay").checked) {
        appendOut(`\n   ⚡ credit-এ pay করছি (${rid})...`);
        const pr = await payCredit(rid, token);
        paidNow = (pr.status === 200);
        appendOut(paidNow
          ? `   ✅ PAID! reservation ${rid} — expire হবে না।`
          : `   ⚠️ pay হয়নি (HTTP ${pr.status}): ${JSON.stringify(pr.data || {}).slice(0, 200)}`);
      }
      const paidFlag = paid || paidNow;
        if (sess) noteSlot(cname, sess.start_at_in_tc_time_zone, date);
        html += `<div class="rescard">`
          + `<div class="sid" style="display:none">${s.id}</div>`
          + `<div class="ctr"><b>${cname}</b>`
          + (loc ? `\n🗺️ <a href="${loc}" target="_blank" rel="noopener" style="color:#38bdf8">Google Maps-এ location খুলুন</a>` : "")
          + (sess && sess.start_at_in_tc_time_zone ? `\n📅 ${sess.start_at_in_tc_time_zone} — সিট ${sess.available_seats ?? "?"}` : "")
          + (sess && sess.verification_code ? `\n🔑 code ${sess.verification_code}` : "")
          + (rid ? `\n🎫 reservation id: ${rid}${paidFlag ? " (paid)" : " (unpaid)"}` : "")
        + `</div><div style="margin-top:8px">`
        + (rid && !paidFlag ? `<button class="btn green" id="pb_${rid}" style="margin:4px 6px 0 0;padding:10px 18px;font-size:15px;font-weight:700" onclick='freePay(${JSON.stringify(rid)})'>⚡ এখনই PAY করুন</button><span class="cd" id="cd_${rid}" data-exp="${Date.now() + 90000}" style="font-size:13px;color:#fbbf24;margin-left:6px"></span>` : "")
        + (rid && paidFlag ? `<b style="color:#22c55e;font-size:15px">✅ PAID</b>` : "")
        + `<button class="btn green" style="margin:4px 6px 0 0;padding:8px 16px" onclick='bookIt(${JSON.stringify(s.id)}, ${JSON.stringify(rid || "")})'>📌 এই বাটন কাজ নেই (reservation আগেই হয়েছে)</button>`
          + `<button class="btn" style="margin:4px 6px 0 0;padding:8px 16px" onclick='claimAndPay(${JSON.stringify(date)}, ${JSON.stringify(cat)}, ${fullIdx}, ${JSON.stringify((sess && sess.start_at_in_tc_time_zone) || "")}, ${JSON.stringify((sess && sess.verification_code) || "")}, ${JSON.stringify(rid || "")})'>⚡ এটাই নিন + Pay</button>`
          + (rid ? `<button class="btn red" style="margin:4px 6px 0 0;padding:8px 16px" onclick='cancelOne(${JSON.stringify(rid)})'>❌ Cancel</button>` : "")
          + `</div></div>`;
      } else {
        const msg = JSON.stringify(res && (res.errors || res)).slice(0, 200);
        const wait = (r.status === 422) ? parseWait(msg) : 0;
        if (wait) {
          appendOut(`\n   ⏳ cooldown ${wait} মিনিট`);
          html += `<div class="info">⏳ ${date}: cooldown ${wait} মিনিট — পরের তারিখে গেলাম।</div>`;
          break;
        }
        const already = /already has a reservation/i.test(msg);
        if (already) {
          appendOut(`\n   ⚠️ আগে থেকে reservation আছে।`);
          const possFmt = (poss || "").replace(/(Khulna Technical Training Centre\s*\(id 156\))/, "🎯 $1");
          html += `<div class="rescard">`
            + `<div class="sid" style="display:none">${s.id}</div>`
            + `<div class="ctr">🏙️ ${scity}${possFmt ? `\n<b>সম্ভাব্য center:</b> ${possFmt}` : ""}`
            + `</div><div style="margin-top:8px">`
            + `<span class="muted">Booking নেওয়া যাবে না — আগেরটা ❌ Cancel করুন।</span>`
            + `</div></div>`;
        } else {
          appendOut(`\n   ❌ HTTP ${r.status}: ${explainErr(res)}`);
        }
      }
      await new Promise(x => setTimeout(x, 1200));
    }
  }
  html += `<div class="info" style="margin-top:12px">মনে রাখবেন: প্রতিটা session-এ reservation তৈরি হয়েছে (unpaid)। পছন্দেরটা রাখুন, বাকিগুলো ❌ Cancel করুন।</div>`;
  $("status").innerHTML = html;
  } catch (e) { out("❌ ব্যতিক্রম: " + (e && e.message)); }
  finally { busy = false; }
}

function bookIt(sid, rid) {
  out(`📌 Book: session ${String(sid).slice(0, 24)}…\n\nScan-এর সময়েই reservation তৈরি হয়েছে (rid ${rid || "?"}) — এটি এখন account-এ আছে।\n\n✅ এটা রাখতে চাইলে শীঘ্রই paid করে নিন (💰 Free Pay if credit থাকে, নাহলে ওয়েবসাইটে payment)। অপ্রদেয় reservation কয়েক মিনিটে expire হয়ে যাবে।\n\n💡 এক category-তে একটার বেশি reservation নেওয়া যায় না — অন্য session চেষ্টা করতে হলে আগেরটা ছাড়ুন (Cancel / expire)।`);
}

async function payCredit(rid, token) {
  return await api("/individual_labor_space/reservation_credits/use", token || getToken(), {
    method: "POST", body: JSON.stringify({ reservation_id: rid }), headers: { "Content-Type": "application/json" }
  });
}

// API-র encrypted session id প্রতি request-এ বদলে যায়, তাই পুরনো unpaid reservation মরে গেলে
// সেটা আর ধরা যায় না। কিন্তু session-এর ক্রম (order) স্থায়ী থাকে, তাই card-এর index দিয়ে
// আবার ঠিক সেই session-টাই ধরা যায় — create করে মিলিয়ে নিয়ে তবেই credit-এ Pay করা হয়।
async function claimAndPay(date, cat, idx, expStart, expCode, rid) {
  const token = getToken(); if (!token) return;
  if (guardBusy()) return;
  if (!PICK_BODY) { out("❌ Scan একবার চালান, তারপর এই বাটন চাপুন।"); return; }
  // ১) আগে চেষ্টা: পুরনো reservation এখনো জীবিত থাকলে সেটাই Pay — কোনো index লাগে না
  if (rid) {
    out("⚡ আগে পুরনো reservation ${rid} চেষ্টা করছি...");
    const q = await payCredit(rid, token);
    if (q.status === 200) {
      out(`✅ PAID! reservation ${rid}\nএটাই আপনার booking — expire হবে না। বাকি unpaid নিজে থেকেই চলে যাবে।`);
      return;
    }
    out(`   পুরনোটা আর নেই (HTTP ${q.status}) — নতুন করে বানাচ্ছি...`);
  }
  try {
    out(`⚡ ${date} — session #${idx + 1} নতুন করে বানিয়ে Pay করছি...`);
    const ls = await api(`/individual_labor_space/exam_sessions?category_id=${cat}&exam_date=${date}&available_seats=greater_than::0&per_page=1000`, token);
    if (ls.status === 401) { out("❌ 401 — token ভুল/মেয়াদ শেষ।"); return; }
    const all = (ls.data && ls.data.exam_sessions) || [];
    if (!all[idx]) { out(`❌ এখন ${all.length}টা session — #${idx + 1} নেই। Scan আবার চালান।`); return; }
    const r = await api("/individual_labor_space/exam_reservations", token, {
      method: "POST", body: JSON.stringify({ ...PICK_BODY, exam_session_id: all[idx].id }),
      headers: { "Content-Type": "application/json" }
    });
    if (r.status !== 200) {
      const msg = JSON.stringify(r.data && (r.data.errors || r.data));
      const wait = (r.status === 422) ? parseWait(msg) : 0;
      out(`❌ বানানো যায়নি (HTTP ${r.status}): ${msg.slice(0, 200)}`
        + (wait ? `\n⏳ ${wait} মিনিট অপেক্ষা করুন, তারপর আবার চাপুন।` : ""));
      return;
    }
    const es = (r.data && r.data.exam_session) || {};
    const rid = r.data.id || ((r.data.reservation || {}).id);
    // card-এর সাথে না মিললে Pay করব না — ভুল session-এ টাকা/credit যাওয়া এড়াতে
    if (expStart && es.start_at_in_tc_time_zone && es.start_at_in_tc_time_zone !== expStart) {
      out(`❌ সময় মিলছে না (card: ${expStart}, পাওয়া গেল: ${es.start_at_in_tc_time_zone}) — Pay করা হলো না। Scan আবার চালান।`);
      return;
    }
    if (expCode && es.verification_code && es.verification_code !== expCode) {
      out(`❌ code মিলছে না (card: ${expCode}, পাওয়া গেল: ${es.verification_code}) — Pay করা হলো না। Scan আবার চালান।`);
      return;
    }
    const rc = (r.data && r.data.test_center) || {};
    noteSlot(rc.test_center_name || rc.name || "", es.start_at_in_tc_time_zone, date);
    const pr = await payCredit(rid, token);
    if (pr.status === 200) {
      out(`✅ PAID! ${es.start_at_in_tc_time_zone || ""} — reservation ${rid}, code ${es.verification_code}\n`
        + (es.location_link ? `🗺️ ${es.location_link}\n` : "")
        + `এটাই আপনার booking — expire হবে না। বাকি unpaid নিজে থেকেই চলে যাবে।`);
    } else {
      out(`❌ Pay হয়নি (HTTP ${pr.status}): ${JSON.stringify(pr.data || {}).slice(0, 200)}`);
    }
  } finally { busy = false; }
}

// Pay সফল হলে কার্ডের বাটনটাই "PAID" বানিয়ে দেয় — যাতে ভুল করে আবার চাপা না যায়
function markPaid(rid, code) {
  const b = document.getElementById("pb_" + rid);
  if (b) b.outerHTML = `<b style="color:#22c55e;font-size:15px">✅ PAID${code ? " — " + code : ""}</b>`;
  const c = document.getElementById("cd_" + rid);
  if (c) c.remove();
}
// ---------- মুখস্থ (center -> সময়) ----------
function hhmm(t) {
  const m = /(\d{1,2}):(\d{2})/.exec(String(t || ""));
  if (!m) return "";
  return (m[1].length === 1 ? "0" + m[1] : m[1]) + ":" + m[2];
}
const SLOTS_KEY = "ba_slots";
function loadSlots() {
  try { return JSON.parse(localStorage.getItem(SLOTS_KEY) || "{}") || {}; } catch (e) { return {}; }
}
function noteSlot(center, timeStr, date) {
  const c = String(center || "").trim(), t = hhmm(timeStr), d = String(date || "").trim();
  if (!c || !t) return;
  const all = loadSlots();
  all[c] = all[c] || { _all: [], byDate: {} };
  if (all[c]._all.indexOf(t) < 0) { all[c]._all.push(t); all[c]._all.sort(); }
  if (d) {
    all[c].byDate[d] = all[c].byDate[d] || [];
    if (all[c].byDate[d].indexOf(t) < 0) { all[c].byDate[d].push(t); all[c].byDate[d].sort(); }
  }
  try { localStorage.setItem(SLOTS_KEY, JSON.stringify(all)); } catch (e) {}
  fillTimeSel();
}
function fillTimeSel() {
  const sel = $("timeSel"); if (!sel) return;
  const keep = sel.value;
  const c = $("centerSel") ? $("centerSel").value : "";
  const date = $("oneday") ? $("oneday").value.trim() : "";
  const all = loadSlots();
  const rec = c ? all[c] : null;
  const forDate = (rec && date && rec.byDate && rec.byDate[date]) ? rec.byDate[date] : null;
  const times = (forDate || (rec ? rec._all : [])).filter(t => /^\d{2}:\d{2}$/.test(t)).sort();
  sel.innerHTML = `<option value="">— সব সময় —</option>` + times.map(t => `<option value="${t}">${t}</option>`).join("");
  if (keep && times.indexOf(keep) >= 0) sel.value = keep;
  const hint = $("slotHint");
  if (!hint) return;
  if (!c) hint.textContent = "আগে লক্ষ্য center বাছুন — তারপর ওই center-এর সময় দেখাবে।";
  else if (!times.length) hint.textContent = "এই center-এর সময় এখনো শেখা হয়নি। 🔎 বাটনে চাপলে পরীক্ষা করে শিখে নেবে (Pay করবে না)।";
  else hint.textContent = (forDate ? `${c} — ${date} তারিখে: ` : `${c} — সাধারণ সময়: `) + times.join(", ");
}

// নির্দিষ্ট তারিখে ওই center-এর সময়গুলো খুঁজে শেখে (Pay করে না)
async function learnSlots() {
  const token = getToken(); if (!token) return;
  const cat = $("cat").value || 159, city = $("city").value;
  const wantCenter = $("centerSel") ? $("centerSel").value : "", date = $("oneday").value.trim();
  if (!date) { out("❌ আগে উপরের ক্যালেন্ডার থেকে তারিখ বাছুন।"); return; }
  if (!wantCenter) { out("❌ আগে লক্ষ্য center বাছুন।"); return; }
  if (guardBusy()) return;
  const btn = $("learnBtn");
  try {
    const occ = Number($("occId").value) || 2061, lang = $("langSel").value || "LOABB";
    if (btn) btn.disabled = true;
    out(`🔎 <b>${date}</b> তারিখে <b>${wantCenter}</b>-এর সময় খুঁজছি…<br><span style="opacity:.75">প্রতিটি পরীক্ষার পর ~২ মিনিট cooldown লাগে। <b>Pay করা হবে না</b> — শুধু কোন সময় আছে তা শেখা। শেষে একটি unpaid reservation থেকে যাবে, তাই এরপর ~২ মিনিট অপেক্ষা করে Auto-Pay চালান।</span>`);
    const got = [];
    for (let attempt = 1; attempt <= 12; attempt++) {
      const r = await api(`/individual_labor_space/exam_sessions?category_id=${cat}&exam_date=${date}&available_seats=greater_than::0&per_page=1000`, token);
      if (r.status !== 200) { out(`❌ list ব্যর্থ HTTP ${r.status}`); return; }
      const s = (r.data && r.data.exam_sessions) || [];
      if (!s.length) { out(`❌ ${date}-এ কোনো session নেই।`); return; }
      let pick = -1;
      for (let i = 0; i < s.length; i++) {
        if (cityCentersLabel((s[i].test_center || {}).city, centerCache || {}).indexOf(wantCenter) >= 0) { pick = i; break; }
      }
      if (pick < 0) { out(`❌ ${date}-এ "${wantCenter}" নেই।`); return; }
      const body = { occupation_id: occ, language_code: lang, exam_session_id: s[pick].id,
        methodology: "in_person", site_id: null, site_city: null, hold_id: null, duration: null, start_at: null };
      const c = await api("/individual_labor_space/exam_reservations", token,
        { method: "POST", body: JSON.stringify(body), headers: { "Content-Type": "application/json" } });
      if (c.status === 422) { await waitWithCd(65000, "আগের unpaid reservation আছে — অপেক্ষা করছি…"); continue; }
      if (c.status !== 201 && c.status !== 200) { out(`❌ Reserve ব্যর্থ HTTP ${c.status}`); return; }
      const res = c.data || {}, es = res.exam_session || {}, tc = res.test_center || {};
      const real = resolveCenterFromLoc(es.location_link || es.location || "");
      const nm = (real && real.name) || tc.test_center_name || "?";
      const t = hhmm(es.start_at_in_tc_time_zone);
      noteSlot(nm, es.start_at_in_tc_time_zone, date);
      if (nm === wantCenter) { got.push(t || "?"); out(`<div>✅ #${attempt} <b>${nm}</b> · সময় <b>${t || "?"}</b> — মিলেছে</div>`); }
      else { out(`<div>· #${attempt} <b>${nm}</b> · ${t || "?"} — এটা অন্য center</div>`); }
      if (attempt < 12) await waitWithCd(125000, "পরের session পরীক্ষা করছি (cooldown)");
    }
    out(`🏁 শেষ। <b>${wantCenter}</b>-এ ${date} তারিখে পাওয়া সময়: <b>${got.length ? got.join(", ") : "পাওয়া যায়নি"}</b><br>এখন উপরের সময় ড্রপডাউন থেকে বেছে নিয়ে ⚡ Auto-Pay চালান।`);
  } finally { busy = false; if (btn) btn.disabled = false; }
}

// শহর বেছে নিলে লক্ষ্য center-র তালিকা বদলায়
function fillCenterSel() {
  const sel = $("centerSel");
  if (!sel) return;
  const keep = sel.value;
  const want = $("city").value;
  const map = centerCache || {};
  let h = `<option value="">— যেকোনো center —</option>`;
  const cities = Object.keys(map).filter(c => !want || c === want).sort((a, b) => a.localeCompare(b, "bn"));
  for (const c of cities) {
    for (const x of (map[c] || []).slice().sort((a, b) => String(a.name).localeCompare(String(b.name)))) {
      const q = String(x.name).replace(/\u0022/g, "&quot;");
      h += `<option value="${q}">${x.name} (${c})</option>`;
    }
  }
  sel.innerHTML = h;
  if (keep && Array.prototype.some.call(sel.options, o => o.value === keep)) sel.value = keep;
  fillTimeSel();
}

async function waitWithCd(ms, label) {
  for (let left = Math.round(ms / 1000); left > 0; left--) {
    $("status").innerHTML = `<div>⏳ ${label}<br><b>${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}</b> বাকি — পেজটা বন্ধ করবেন না</div>`;
    await new Promise(x => setTimeout(x, 1000));
  }
}

// লক্ষ্য (center + তারিখ + সময়) বেছে দিলে এমনটাই খুঁজে সাথে সাথে Pay করে দেয়
async function autoPayTarget() {
  const token = getToken(); if (!token) return;
  const cat = $("cat").value || 159;
  const city = $("city").value;
  const wantCenter = $("centerSel") ? $("centerSel").value : "";
  const wantTime = $("tmLive") ? $("tmLive").value : "সব সময়";
  const date = $("oneday").value.trim();
  if (!date) { out("❌ আগে উপরের ক্যালেন্ডার থেকে <b>একদিনের তারিখ</b> বাছুন।"); return; }
  if (guardBusy()) return;
  try {
    const occ = Number($("occId").value) || 2061;
    const lang = $("langSel").value || "LOABB";
    out(`⚡ লক্ষ্য: <b>${wantCenter || "যেকোনো center"}</b> · তারিখ <b>${date}</b> · সময়-নিয়ম <b>${wantTime || "সব সময়"}</b><br>Scanning...<br><span style="opacity:.75">⚠️ এক category-তে মাত্র একটি reservation — মিলে গেলেই Pay হয়ে থামবে। প্রতিটি পরীক্ষার পর ~২ মিনিট cooldown লাগে।</span>`);
    for (let attempt = 1; attempt <= 25; attempt++) {
      const r = await api(`/individual_labor_space/exam_sessions?category_id=${cat}&exam_date=${date}&available_seats=greater_than::0&per_page=1000`, token);
      if (r.status !== 200) { out(`❌ session list ব্যর্থ HTTP ${r.status}<br>${JSON.stringify(r.data || {}).slice(0, 200)}`); return; }
      const s = (r.data && r.data.exam_sessions) || [];
      if (!s.length) { out(`❌ ${date}-এ এই category-তে কোনো ফাঁকা session নেই।`); return; }
      let pick = -1;
      if (wantCenter) {
        for (let i = 0; i < s.length; i++) {
          const bucket = cityCentersLabel((s[i].test_center || {}).city, centerCache || {});
          if (bucket.indexOf(wantCenter) >= 0) { pick = i; break; }
        }
        if (pick < 0) { out(`❌ ${date}-এ "${wantCenter}"-এর কোনো session নেই। (শহরের নাম ঠিক আছে কিনা দেখুন।)`); return; }
      } else if (city) {
        for (let i = 0; i < s.length; i++) { if ((s[i].test_center || {}).city === city) { pick = i; break; } }
        if (pick < 0) { out(`❌ ${date}-এ ${city} নেই।`); return; }
      } else { pick = 0; }
      const body = { occupation_id: occ, language_code: lang, exam_session_id: s[pick].id,
        methodology: "in_person", site_id: null, site_city: null, hold_id: null, duration: null, start_at: null };
      const c = await api("/individual_labor_space/exam_reservations", token,
        { method: "POST", body: JSON.stringify(body), headers: { "Content-Type": "application/json" } });
      if (c.status === 422) { await waitWithCd(65000, `আগের unpaid reservation আছে — অপেক্ষা করছি…`); continue; }
      if (c.status !== 201 && c.status !== 200) { out(`❌ Reserve ব্যর্থ HTTP ${c.status}<br>${JSON.stringify(c.data || {}).slice(0, 200)}`); return; }
      const res = c.data || {};
      const es = res.exam_session || {};
      const tc = res.test_center || {};
      const real = resolveCenterFromLoc(es.location_link || es.location || "");
      const t = es.start_at_in_tc_time_zone || "";
      noteSlot((real && real.name) || tc.test_center_name, t, date);
      const centerOk = !wantCenter || (real && real.name === wantCenter);
      const tchk = timeOkLive(t);
      const timeOk = tchk.ok;
      out(`<div>🔎 পরীক্ষা #${attempt} → <b>${real && real.name ? real.name : (tc.test_center_name || "?")}</b> · ${t || "সময় নেই"}<br>&nbsp;&nbsp;center ${centerOk ? "✅" : "❌"} · সময় ${timeOk ? "✅" : "❌"} (${tchk.why})</div>`);
      if (centerOk && timeOk) {
        const p = await payCredit(res.id, token);
        if (p.status === 200) {
          $("status").innerHTML = `<div class="rescard"><div class="ctr">`
            + `<b style="color:#22c55e;font-size:17px">✅ PAID — কাজ শেষ, আপনাকে আর কিছু করতে হবে না</b>`
            + `<br>🏫 ${(real && real.name) || tc.test_center_name || "?"}`
            + (real && real.map ? ` · <a href="${real.map}" target="_blank" rel="noopener" style="color:#38bdf8">Google Maps</a>` : "")
            + `<br>📅 ${t} · সিট ${es.available_seats != null ? es.available_seats : "?"}`
            + `<br>🔑 code ${es.verification_code || "?"}`
            + `<br>🎫 reservation ${res.id}`
            + `</div></div>`;
          return;
        }
        out(`❌ Pay ব্যর্থ HTTP ${p.status}<br>${JSON.stringify(p.data || {}).slice(0, 200)}`);
        return;
      }
      if (attempt < 25) await waitWithCd(125000, `মিলেনি — পরেরটা পরীক্ষা করছি (cooldown)`);
    }
    out(`⏹️ ২৫টি session পরীক্ষা করা হলো, কিন্তু লক্ষ্য মিলেনি। অন্য তারিখ বা অন্য category ব্যবহার করুন।`);
  } finally { busy = false; }
}

// প্রতিটি unpaid কার্ডে countdown — reservation অল্প সময়ের মধ্যেই expire হয়
setInterval(() => {
  document.querySelectorAll(".cd").forEach((el) => {
    const left = Math.round((Number(el.dataset.exp) - Date.now()) / 1000);
    if (left <= 0) { el.textContent = "⏳ সময় শেষ — Scan আবার চালান"; el.style.color = "#f87171"; return; }
    el.textContent = "⏳ " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0") + " বাকি";
    if (left <= 20) el.style.color = "#f87171";
  });
}, 1000);

async function freePay(rid) {
  const token = getToken(); if (!token) return;
  out(`⏳ reservation ${rid}-এ credit-এ payment দিচ্ছি (reservation_credits/use)...`);
  const r = await payCredit(rid, token);
  if (r.status === 200) {
    const code = (r.data && (r.data.exam_session || {}).verification_code)
      || (r.data && r.data.verification_code) || "";
    markPaid(rid, code);
    out(`✅ FREE BOOKING! reservation ${rid} এখন paid — expire হবে না।`
      + (code ? `\n🔑 code: ${code}` : "")
      + ((r.data && (r.data.exam_session || {}).location_link) ? `\n🗺️ ${(r.data.exam_session || {}).location_link}` : ""));
  } else {
    const msg = JSON.stringify(r.data || {});
    const gone = /already canceled|not found|no longer available/i.test(msg);
    const cd = document.getElementById("cd_" + rid);
    if (gone && cd) cd.innerHTML = ` <b style="color:#f87171">expire হয়ে গেছে</b>`;
    out(`❌ credit-এ pay হয়নি (HTTP ${r.status}):\n${msg.slice(0, 300)}\n\n`
      + (gone
        ? "→ এই reservation আর নেই। **Scan আবার চালান** এবং নতুন কার্ডের ⚡ বাটন দ্রুত চাপুন — create ও pay একসাথে হলেই কাজ করে।"
        : "→ credit না থাকলে ওয়েবসাইটে গিয়ে payment/free-rebook দিন।"));
  }
}

async function cancelOne(id) {
  const token = getToken(); if (!token) return;
  if (!confirm("Reservation " + id + " cancel করবেন?")) return;
  out(`⏳ Cancel করছি (reservation ${id})...`);
  const r = await api(`/individual_labor_space/exam_reservations/${id}/cancel`, token, {
    method: "POST", body: JSON.stringify({ cancellation_reason: "user requested cancellation" }), headers: { "Content-Type": "application/json" }
  });
  if (r.status === 200) {
    out(`✅ Reservation ${id} cancel হয়েছে।\n\nএখন category মুক্ত — নতুন booking নিতে পারবেন।`);
  } else if (r.status === 404) {
    out(`ℹ️ Reservation ${id} পাওয়া যায়নি — সেটা probably অপ্রদেয় (unpaid) ছিল এবং নিজে থেকেই expire হয়ে গেছে।\n\nঅপ্রদেয় reservation cancel করতে হয় না; ওরা কয়েক মিনিটে নিজে সরে যায়। শুধু paid/booked reservation-গুলোকে Cancel দিলে কাজ করে।`);
  } else {
    out(`❌ Cancel ব্যর্থ (HTTP ${r.status}):\n` + JSON.stringify(r.data || {}).slice(0, 300));
  }
}

async function myReservations() {
  const token = getToken(); if (!token) return;
  out("📋 রিজার্ভেশন আনছি...");
  const r = await api("/individual_labor_space/exam_reservations?per_page=100", token);
  if (r.status === 401) { out("❌ 401 — token শেষ।"); return; }
  if (r.status !== 200) { out("❌ HTTP " + r.status + "\n" + JSON.stringify(r.data || {}).slice(0, 300)); return; }
  const arr = Array.isArray(r.data) ? r.data : (r.data && (r.data.exam_reservations || r.data.reservations || r.data.data)) || [];
  if (!arr.length) { out("📭 কোনো reservation নেই।"); return; }
  let html = `<b>📋 মোট ${arr.length}টা রিজার্ভেশন</b>`;
  for (const x of arr) {
    const tc = x.test_center || {};
    const es = x.exam_session || {};
    const cname = tc.test_center_name || tc.name || "?";
    noteSlot(cname, es.start_at_in_tc_time_zone, x.exam_date || es.start_date_in_tc_time_zone || "");
    const rid = x.id;
    const paid = x.paid ? "paid" : "unpaid";
    const paidFlag = !!x.paid;
    html += `<div class="rescard">`
      + `<div class="ctr"><b>${cname}</b> — id ${tc.test_center_id || tc.id || "?"}`
      + `\n📅 ${es.start_at_in_tc_time_zone || x.exam_date || "?"}`
      + `\n🎫 id ${rid} | status ${x.reservation_status || x.status || "?"} | ${paid}`
      + (es.verification_code ? `\n🔑 code ${es.verification_code}` : "")
      + (es.location_link ? `\n🗺️ <a href="${es.location_link}" target="_blank" rel="noopener" style="color:#38bdf8">Google Maps-এ খুলুন</a>` : "")
      + `</div><div style="margin-top:8px">`
      + (paidFlag
        ? `<b style="color:#22c55e;font-size:15px">✅ PAID</b>`
        : `<button class="btn green" id="pb_${rid}" style="margin:4px 6px 0 0;padding:10px 18px;font-size:15px;font-weight:700" onclick='freePay(${JSON.stringify(rid)})'>⚡ এখনই PAY করুন</button>`)
      + `<button class="btn red" style="margin:4px 6px 0 0;padding:8px 16px" onclick='cancelOne(${JSON.stringify(rid)})'>❌ Cancel</button>`
      + `</div></div>`;
  }
  $("status").innerHTML = html;
}

var __ticketNames = {};
var __ticketNamesToken = "";
async function getProfileName(token) {
  if (__ticketNamesToken === token && __ticketNames["profile"]) return __ticketNames["profile"];
  __ticketNames = {};
  __ticketNamesToken = token;
  var endpoints = [
    "/individual_labor_space/profile",
    "/individual_labor_space/me",
    "/individual_labor_space/account",
    "/sessions/me",
    "/user/profile"
  ];
  for (var ep of endpoints) {
    try {
      var r = await api(ep, token);
      if (r.status === 200 && r.data) {
        var d = r.data;
        var n = "";
        if (d.full_name) n = d.full_name;
        else if (d.name) n = d.name;
        else if (d.first_name && d.last_name) n = d.first_name + " " + d.last_name;
        else if (d.first_name) n = d.first_name;
        else if (d.data) {
          var dd = d.data;
          if (dd.full_name) n = dd.full_name;
          else if (dd.name) n = dd.name;
          else if (dd.first_name && dd.last_name) n = dd.first_name + " " + dd.last_name;
          else if (dd.first_name) n = dd.first_name;
        }
        if (n && n.trim()) {
          __ticketNames["profile"] = n.trim();
          return n.trim();
        }
      }
    } catch(e) {}
  }
  return "";
}

async function downloadTickets() {
  const token = getToken(); if (!token) return;
  out("⏳ Reservation তালিকা আনছি...");
  const r = await api("/individual_labor_space/exam_reservations?per_page=100", token);
  if (r.status === 401) { out("❌ 401 — token শেষ।"); return; }
  if (r.status !== 200) { out("❌ HTTP " + r.status + "\n" + JSON.stringify(r.data || {}).slice(0, 300)); return; }
  const arr = Array.isArray(r.data) ? r.data : (r.data && (r.data.exam_reservations || r.data.reservations || r.data.data)) || [];
  if (!arr.length) { out("📭 কোনো reservation নেই।"); return; }

  const doneSt = ["completed", "canceled", "cancelled", "payment_failed", "expired", "failed"];
  const stOf = x => (x.reservation_status || x.status || "").toString().toLowerCase();
  const active = arr.filter(x => !doneSt.includes(stOf(x)));
  if (!active.length) { out("📭 কোনো active (reserved) reservation নেই — শুধু active booking-এর ticket download হয়।"); return; }

  let html = `<b>🎫 ${active.length}টা active reservation — যেটা চান তার ⬇️ Download Ticket চাপুন</b>`;
  for (let i = 0; i < active.length; i++) {
    const x = active[i];
    const id = x.id || x.reservation_id;
    const tc = x.test_center && (x.test_center.name || x.test_center.test_center_name) || "?";
    const cid = x.test_center && (x.test_center.test_center_id || x.test_center.id) || "?";
    const es = x.exam_session || {};
    const when = es.start_at_in_tc_time_zone || es.exam_date || x.exam_date || "?";
    const paid = x.paid ? "paid" : "unpaid";
    html += `<div class="rescard">`
      + `<div class="sid">${id}</div>`
      + `<div class="ctr"><span style="color:#4ade80;font-weight:bold">${tc}</span> — id ${cid}`
      + `\n📅 ${when} | status ${x.reservation_status || x.status || "?"} | ${paid}`
      + `</div><div style="margin-top:8px">`
      + `<button class="btn green" style="margin:4px 6px 0 0;padding:8px 16px" onclick='downloadTicketPdf(${JSON.stringify(id)})'>⬇️ Download Ticket</button>`
      + `</div></div>`;
  }
  $("status").innerHTML = html;
}

async function downloadTicketPdf(id) {
  const token = getToken(); if (!token) return;
  out(`⏳ Ticket ডাউনলোড করছি: ${id}...`);
  try {
    var name = await getProfileName(token);
    var tName = name || "";
    var cleanName = tName.replace(/[^a-zA-Z0-9\u0980-\u09FF ]/g, "").replace(/\s+/g, "_");
    var fname = cleanName ? (cleanName + "_Appointment_Ticket_" + id + ".pdf") : ("Appointment_Ticket_" + id + ".pdf");

    const resp = await fetch(BASE + `/individual_labor_space/tickets/${id}/show_pdf`, {
      headers: { Authorization: token, Accept: "application/pdf" }
    });
    if (resp.status === 401) { out("❌ 401 — token শেষ, নতুন login করুন।"); return; }
    if (!resp.ok) {
      const txt = await resp.text().catch(() => "");
      out("❌ HTTP " + resp.status + " " + txt.slice(0, 150));
      return;
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = fname;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 8000);
    out(`✅ Download শুরু: ${fname}`);
  } catch (e) {
    out("❌ error: " + e.message);
  }
}

function showMsg(el, text, cls) {
  el.innerHTML = "";
  if (!text) return;
  const d = document.createElement("div");
  d.className = "msg " + cls;
  d.textContent = text;
  el.appendChild(d);
}

$("togglePass").onclick = function () {
  const pw = $("password");
  const show = pw.type === "password";
  pw.type = show ? "text" : "password";
  this.textContent = show ? "🙈" : "👁";
};

async function apiPost(path, payload) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  let data = null;
  try { data = await r.json(); } catch (e) {}
  return { status: r.status, data };
}

$("sendOtp").onclick = async function () {
  const login = $("email").value.trim();
  const password = $("password").value;
  if (!login || !password) return showMsg($("res1"), "Email এবং password দিন।", "err");
  this.disabled = true;
  showMsg($("res1"), "পাঠানো হচ্ছে...", "ok");
  let status = 0, data = null;
  try {
    const r = await apiPost(BASE + "/sessions/login", { user: { login, password, otp_method: "email", fe_app: "legislator" } });
    status = r.status; data = r.data;
  } catch (e) {
    showMsg($("res1"), "সংযোগ ব্যর্থ — ইন্টারনেট ও সার্ভার চেক করে আবার চেষ্টা করুন।", "err");
    this.disabled = false;
    return;
  }
  this.disabled = false;
  if (status === 200) {
    showMsg($("res1"), "OTP কোড ইমেইলে পাঠানো হয়েছে।", "ok");
    $("step2").style.display = "";
    if (data && data.otp_code) $("otp").value = data.otp_code;
  } else {
    showMsg($("res1"), String((data && (data.error || data.message)) || ("বিফল (HTTP " + status + ")")), "err");
  }
};

$("verifyOtp").onclick = async function () {
  const login = $("email").value.trim();
  const password = $("password").value;
  const otp = $("otp").value.trim();
  if (!otp) return showMsg($("res2"), "OTP কোড দিন।", "err");
  this.disabled = true;
  showMsg($("res2"), "যাচাই হচ্ছে...", "ok");
  let status = 0, data = null;
  try {
    const r = await apiPost(BASE + "/sessions/otp", { user: { login, password, otp_attempt: otp, fe_app: "legislator", otp_method: "email" } });
    status = r.status; data = r.data;
  } catch (e) {
    showMsg($("res2"), "সংযোগ ব্যর্থ।", "err");
    this.disabled = false;
    return;
  }
  this.disabled = false;
  if (status === 200 && data && data.access_payload) {
    const ap = data.access_payload;
    const tok = ap.access || "";
    $("token").value = tok;
    try { localStorage.setItem("ba_token", tok); } catch (e) {}
    let extra = "✅ Login সফল! Token token box-এ বসানো হয়েছে।\nমেয়াদ শেষ: " + (ap.access_expires_at || "?");
    showMsg($("res2"), extra, "ok");
    populateCitySelect();
  } else {
    showMsg($("res2"), String((data && (data.error || data.message)) || ("বিফল (HTTP " + status + ")")), "err");
  }
};
</script>

</body>
</html>
'''

RS_BASE = "https://svp-international-api.pacc.sa/api/v1"
RS_ORIGIN = "https://svp-international.pacc.sa"

# ---------------------------------------------------------------------------
# Online multi-user state.
# Local version kept RS_RES in a global, which is safe for one person on one
# PC. Online everybody shares the same process/IP, so each browser gets its
# own cookie ("sid") and its own reservation/token state.
# ---------------------------------------------------------------------------
SID_RE = re.compile(r"^[A-Za-z0-9_-]{16,128}$")
STATE_LOCK = threading.Lock()
SESSIONS = {}
SESSION_TTL = 12 * 3600          # forget idle sessions after 12 hours
MAX_SESSIONS = 5000


def _new_state():
    return {
        "occupation_id": None,
        "category_id": None,
        "reservation_id": None,
        "token": None,
        "_t": time.time(),
    }


def _prune_sessions():
    now = time.time()
    if len(SESSIONS) < MAX_SESSIONS:
        return
    dead = [k for k, v in SESSIONS.items() if now - v.get("_t", 0) > SESSION_TTL]
    for k in dead:
        SESSIONS.pop(k, None)
    if len(SESSIONS) >= MAX_SESSIONS:
        items = sorted(SESSIONS.items(), key=lambda kv: kv[1].get("_t", 0))
        for k, _ in items[: len(items) // 2]:
            SESSIONS.pop(k, None)


def rs_api(token, path, method="GET", body=None, timeout=40):
    token = (token or "").strip()
    if token.lower().startswith("bearer "):
        token = token[7:]
    if not path.startswith("/"):
        path = "/" + path
    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json",
        "Authorization": "Bearer " + token,
    }
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
        headers["Origin"] = RS_ORIGIN
        headers["Referer"] = RS_ORIGIN + "/"
    req = urllib.request.Request(RS_BASE + path, headers=headers, data=data, method=method)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        raw = r.read().decode("utf-8", "replace")
        try:
            return r.status, json.loads(raw)
        except Exception:
            return r.status, raw
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return -1, str(e)


RS_HTML = """<!doctype html>
<html lang="bn">
<head>
<meta charset="utf-8">
<title>reschedule TTC</title>
<style>
body{font-family:Segoe UI,Tahoma,Arial,sans-serif;max-width:1100px;margin:20px auto;padding:0 16px;background:#f5f6fa;color:#222}
h1{font-size:22px;border-bottom:2px solid #3b82f6;padding-bottom:8px}
.card{background:#fff;border:1px solid #e2e6ee;border-radius:10px;padding:16px;margin-bottom:16px}
label{font-weight:600;display:block;margin:8px 0 4px}
input[type=text],input[type=date],input[type=email],input[type=password],textarea{width:100%;padding:8px;border:1px solid #cbd2e0;border-radius:6px;box-sizing:border-box;font-size:14px}
details{background:#fff;border:1px solid #e2e6ee;border-radius:8px;padding:8px 12px;margin:10px 0}
summary{cursor:pointer;font-weight:700;color:#1e3a8a}
select#city{width:100%;padding:14px;font-size:18px;font-weight:700;border:3px solid #3b82f6;border-radius:8px;background:#eff6ff;color:#1e3a8a;box-sizing:border-box;cursor:pointer}
select#city:hover{border-color:#2563eb;background:#dbeafe}
textarea{height:90px;font-family:Consolas,monospace;font-size:12px}
button{background:#3b82f6;color:#fff;border:0;border-radius:6px;padding:9px 16px;font-size:14px;cursor:pointer;margin:10px 6px 0 0}
button:hover{background:#2563eb}
button.green{background:#16a34a}
button.green:hover{background:#15803d}
button.gray{background:#64748b}
table{width:100%;border-collapse:collapse;margin-top:10px;font-size:13px}
th,td{border:1px solid #e2e6ee;padding:8px;text-align:left;vertical-align:top}
th{background:#eef2ff}
td .sid{font-family:Consolas,monospace;font-size:11px;word-break:break-all}
.msg{padding:10px 14px;border-radius:6px;margin:10px 0;white-space:pre-wrap;word-break:break-all;font-family:Consolas,monospace;font-size:15px;line-height:1.6}
.ok{background:#f0fdf4;border:1px solid #bbf7d0;color:#166534}
.err{background:#fef2f2;border:1px solid #fecaca;color:#991b1b}
.info{background:#eff6ff;border:1px solid #bfdbfe;color:#1e40af}
.hidden{display:none}
.badge{display:inline-block;background:#dcfce7;color:#166534;border-radius:20px;padding:2px 10px;font-weight:700}
.badge.bogura{background:#fef9c3;color:#854d0e}
.lgok{background:#dcfce7;color:#166534;font-weight:700;text-align:center}
.lgno{background:#fee2e2;color:#991b1b;font-weight:700;text-align:center}
.lgunk{background:#fef3c7;color:#92400e;font-weight:700;text-align:center}
</style>
</head>
<body>
<h1>reschedule TTC <span onclick="toggleTokenBox()" style="cursor:pointer">&amp;</span></h1>
<div id="conn" class="msg hidden"></div>

<div class="card">
<div id="tokenBox" style="display:none">
<label>Main token (reservation owner)</label>
<textarea id="tok" oninput="fillCities()">TOKEN_MAIN</textarea>
<label>Probe token (center reveal-এর জন্য; খালি থাকলে main-ই)</label>
<textarea id="probe">TOKEN_PROBE</textarea>
</div>
<details>
<summary>Main Login</summary>
<label>Main email</label>
<input type="email" id="mail1" autocomplete="username" placeholder="main account email">
<label>Main password</label>
<input type="password" id="pass1" autocomplete="current-password" placeholder="password">
<button onclick="sendOtp(1)">OTP পাঠাও</button>
<div id="step1" style="display:none">
<label>OTP কোড</label>
<input type="text" id="otp1" inputmode="numeric" placeholder="6 digit code">
<button onclick="verifyOtp(1)">যাচাই করো</button>
</div>
<span id="res1r" class="msg hidden"></span>
</details>
<details>
<summary>Probe Login</summary>
<label>Probe email</label>
<input type="email" id="mail2" autocomplete="username" placeholder="probe account email">
<label>Probe password</label>
<input type="password" id="pass2" autocomplete="current-password" placeholder="password">
<button onclick="sendOtp(2)">OTP পাঠাও</button>
<div id="step2" style="display:none">
<label>OTP কোড</label>
<input type="text" id="otp2" inputmode="numeric" placeholder="6 digit code">
<button onclick="verifyOtp(2)">যাচাই করো</button>
</div>
<span id="res2r" class="msg hidden"></span>
</details>
</div>

<div class="card">
<label>Reservation ID</label>
<input type="text" id="rid" placeholder="reservation id">
<button onclick="mainRes()">reservation</button>
<button onclick="loadRes()">reservation দাও</button>
<span id="resInfo" class="msg hidden"></span>
</div>

<div class="card">
<label>City</label>
<select id="city">
<option value="" disabled selected>Select City</option>
<option value="Barishal">Barishal</option>
<option value="Chattogram">Chattogram</option>
<option value="Cumilla">Cumilla</option>
<option value="Dhaka">Dhaka</option>
<option value="Khulna">Khulna</option>
<option value="Rajshahi">Rajshahi</option>
<option value="Mymensingh">Mymensingh</option>
<option value="Nilphamari">Nilphamari</option>
<option value="Sylhet">Sylhet</option>
</select>
<label>Date</label>
<input type="date" id="date">
<button onclick="loadSessions()">session দাও</button>
<label>ভাষা (PACC-র মতো বাছুন — শুধু ওই ভাষার session দেখাবে)</label>
<select id="langSel" onchange="renderSes()">
<option value="">— সব ভাষা —</option>
</select>
<span id="sesInfo" class="msg hidden"></span>
<div id="sesTableWrap"></div>
</div>

<div class="card">
<span id="mainMsg" class="msg hidden"></span>
<button id="dlBtn" class="green" style="display:none" onclick="downloadTicket()">⬇️ Ticket download (updated reservation)</button>
</div>

<div class="card" id="logCard" style="display:none"><b>Log (সব action এখানে দেখাবে)</b>
<div id="logBox" style="max-height:250px;overflow-y:auto;background:#0f172a;color:#e2e8f0;border-radius:6px;padding:8px;font-family:Consolas,monospace;font-size:12px;margin-top:8px"></div>
</div>

<script>
function $(id){return document.getElementById(id)}
function toggleTokenBox(){
  var b=$('tokenBox');
  if(b)b.style.display=(b.style.display==='none')?'':'none';
  var l=$('logCard');
  if(l)l.style.display=(l.style.display==='none')?'':'none';
}
function tok(){return $('tok').value.trim()}
function probe(){var p=$('probe').value.trim();return p?p:tok()}
function log(txt){
  var box=$('logBox');
  var d=new Date();
  var ts=('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2)+':'+('0'+d.getSeconds()).slice(-2);
  box.innerHTML+='<div>['+ts+'] '+txt.replace(/</g,'&lt;')+'</div>';
  box.scrollTop=box.scrollHeight;
}
function show(id,txt,cls){var e=$(id);e.className='msg '+cls;e.textContent=txt;e.classList.remove('hidden');log(txt)}

window.addEventListener('load',function(){
  log('page loaded');
  fillCities();
  try{
    fetch('/ping').then(function(r){return r.json()}).then(function(j){
      var e=$('conn');e.className='msg ok';e.textContent='✓ online server connected — reschedule TTC OK';e.classList.remove('hidden');
      log('server connected: '+j.msg);
    }).catch(function(){
      var e=$('conn');e.className='msg err';e.textContent='✗ server theke respond ashena — internet check korun, abar try korun';e.classList.remove('hidden');
      log('server connect FAIL');
    });
  }catch(err){}
});

async function post(path,obj){
  try{
    var r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obj)});
    return r.json();
  }catch(e){
    show('mainMsg','network error: '+e+'\\ninternet connection check korun, abar try korun','err');
    return {ok:false};
  }
}

async function apiLogin(path,payload){
  try{
    var r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
    var txt=await r.text();
    try{return JSON.parse(txt)}catch(e){return {raw:txt}}
  }catch(e){return {error:'network: '+e}}
}

async function sendOtp(n){
  var mail=$('mail'+n).value.trim();
  var pw=$('pass'+n).value;
  if(!mail||!pw){show('res'+n+'r','email আর password দেন','err');return}
  show('res'+n+'r','OTP পাঠানো হচ্ছে...','info');
  var d=await apiLogin('/api/v1/sessions/login',{user:{login:mail,password:pw,otp_method:'email',fe_app:'legislator'}});
  if(d&&d.otp_code){$('otp'+n).value=d.otp_code}
  if(d&&d.error){show('res'+n+'r','❌ '+d.error,'err');return}
  if(d&&(d.errors||d.message)){show('res'+n+'r','❌ '+(d.message||JSON.stringify(d.errors)),'err');return}
  $('step'+n).style.display='';
  show('res'+n+'r','OTP ইমেইলে গেছে'+(d&&d.otp_code?' (auto-filled)':'')+' — নিচে কোড দিন','ok');
}

async function verifyOtp(n){
  var mail=$('mail'+n).value.trim();
  var pw=$('pass'+n).value;
  var otp=$('otp'+n).value.trim();
  if(!otp){show('res'+n+'r','OTP কোড দেন','err');return}
  show('res'+n+'r','যাচাই হচ্ছে...','info');
  var d=await apiLogin('/api/v1/sessions/otp',{user:{login:mail,password:pw,otp_attempt:otp,fe_app:'legislator',otp_method:'email'}});
  var ap=d&&d.access_payload;
  if(ap&&ap.access){
    if(n===1){$('tok').value=ap.access;fillCities();}
    else{$('probe').value=ap.access;}
    show('res'+n+'r','✅ Success', 'ok');
  }else{
    show('res'+n+'r','❌ '+(d&&(d.message||d.error||JSON.stringify(d.errors||{}))||'verify fail'),'err');
  }
}

async function fillCities(){
  var t=tok();
  if(!t)return;
  try{
    var d=await post('/api/cities',{token:t});
    if(d.ok&&d.cities&&d.cities.length){
      var sel=$('city');var cur=sel.value;sel.innerHTML='';
      d.cities.forEach(function(c){var o=document.createElement('option');o.value=c;o.textContent=c;sel.appendChild(o)});
      if(d.cities.indexOf(cur)>=0){sel.value=cur}
      log('cities updated: '+d.cities.length+' (PACC theke)');
    }
  }catch(e){}
}

async function mainRes(){
  if(!tok()){show('resInfo','mail/OTP verify করুন আগে','err');return}
  show('resInfo','token-এর reservation list আনছি...','info');
  var d=await post('/api/myres',{token:tok()});
  if(!d.ok){show('resInfo','HTTP '+d.code+'\\n'+d.error,'err');return}
  var arr=d.reservations||[];
  if(!arr.length){show('resInfo','কোনো reservation পাওয়া যায়নি (exam_reservations খালি)','err');return}
  var target=null;
  arr.forEach(function(x){if(!target&&x.can_be_rescheduled)target=x;});
  if(target){
    $('rid').value=String(target.id);
    log('reschedulable reservation auto-filled: '+target.id);
    show('resInfo','reschedule-যোগ্য reservation: '+target.id+' — এখন reservation দাও চাপুন','ok');
  }else{
    var first=arr[0];
    $('rid').value=String(first.id);
    log('reservation auto-filled: '+first.id);
    show('resInfo','reservation auto-filled: '+first.id+' (কোনোটাই reschedulable flag নাই)','ok');
  }
}

async function loadRes(){
  if(!tok()){show('resInfo','mail/OTP verify করুন আগে','err');return}
  if(!$('rid').value.trim()){show('resInfo','reservation id দেন','err');return}
  show('resInfo','লোড হচ্ছে...','info');
  var d=await post('/api/reservation',{token:tok(),reservation_id:$('rid').value.trim()});
  if(d.ok){
    var x=d.data;
    window.__resLang=x.language_code||'';
    window.__resCodes=(x.exam_engine_codes||[]).map(function(c){return {code:c.code,iso:c.language_code||'',name:(c.english_name||c.arabic_name||c.code)};});
    show('resInfo',
      'status: '+x.status+' | paid: '+x.paid+
      '\\nlanguage: '+x.language_code+' | category: '+x.category+' | occupation: '+x.occupation+
      '\\ncenter: '+x.center_id+' | '+x.center_name+
      '\\nsession: '+x.session_id+' | '+x.start_tc+
      '\\ncan_reschedule: '+x.can_be_rescheduled,'ok');
    loadLangs();
  }else{
    show('resInfo','HTTP '+d.code+'\\n'+d.error,'err');
  }
}

async function loadLangs(){
  var sel=$('langSel');
  if(!sel)return;
  sel.innerHTML='<option value="">লোড হচ্ছে...</option>';
  var codes=(window.__resCodes||[]).length?window.__resCodes:null;
  if(!codes){
    var d=await post('/api/lang',{token:tok()});
    if(!d.ok||!d.languages||!d.languages.length){
      sel.innerHTML='<option value="">ভাষা পাওয়া যায়নি (reservation দাও আগে)</option>';
      return;
    }
    codes=d.languages.map(function(c){return {code:c.code,iso:c.language_code||'',name:(c.english_name||c.arabic_name||c.code)};});
  }
  window.__codeToIso={};
  var h='<option value="">— সব ভাষা —</option>';
  codes.forEach(function(c){
    window.__codeToIso[c.code]=c.iso;
    h+='<option value="'+c.code+'">'+(c.name||c.code)+(c.iso?' ('+c.iso+')':'')+' — '+c.code+'</option>';
  });
  sel.innerHTML=h;
  if(window.__resLang){
    var rl=String(window.__resLang).toUpperCase();
    for(var i=0;i<sel.options.length;i++){
      var ov=sel.options[i].value.toUpperCase();
      var iso=((window.__codeToIso||{})[sel.options[i].value]||'').toUpperCase();
      if(ov===rl||iso===rl){sel.value=sel.options[i].value;break;}
    }
  }
  renderSes();
}
var __allSes=[];
var __vis=[];
function renderSes(){
  var selV=($('langSel')||{}).value||'';
  var f=selV.trim().toLowerCase();
  var fIso=((window.__codeToIso||{})[selV]||'').toLowerCase();
  __vis=__allSes.filter(function(s){
    if(!f)return true;
    var lg=((s.probedLang||s.language)||'').toLowerCase();
    if(lg.indexOf(f)>=0)return true;
    if(fIso&&lg===fIso)return true;
    return false;
  });
  var lst=__vis;
  var h='<table><tr><th>#</th><th>Session ID</th><th>Center city</th><th>ভাষা</th><th>Action</th></tr>';
  for(var i=0;i<lst.length;i++){
    var s=lst[i];var tc=s.test_center||{};
    var lg=((s.probedLang||s.language)||'').toUpperCase();
    var cls=(lg==='LOABB'||lg==='BN')?'lgok':(lg?'lgno':'lgunk');
    var lbl=lg||'probe করুন';
    h+='<tr>';
    h+='<td>'+(i+1)+'</td>';
    h+='<td class="sid">'+s.id+'</td>';
    h+='<td>'+(tc.city||'')+'</td>';
    h+='<td id="lg'+i+'" class="'+cls+'">'+lbl+'</td>';
    h+='<td><button class="gray" onclick="reveal('+i+')">center+ভাষা probe</button> ';
    h+='<button class="green" id="rb'+i+'" style="display:none" onclick="resched('+i+')">reschedule</button></td>';
    h+='</tr>';
    h+='<tr id="rr'+i+'" class="hidden"><td colspan="5" id="rc'+i+'"></td></tr>';
  }
  h+='</table>';
  $('sesTableWrap').innerHTML=h;
}
async function loadSessions(){
  if(!tok()){show('sesInfo','mail/OTP verify করুন আগে','err');return}
  if(!$('city').value.trim()){show('sesInfo','city দেন','err');return}
  if(!$('date').value){show('sesInfo','date দেন','err');return}
  if(!$('rid').value.trim()){show('sesInfo','reservation id দেন','err');return}
  show('sesInfo','সেশন আসছে...','info');
  var d=await post('/api/sessions',{token:tok(),reservation_id:$('rid').value.trim(),city:$('city').value.trim(),date:$('date').value});
  if(!d.ok){show('sesInfo','HTTP '+d.code+'\\n'+d.error,'err');return}
  __allSes=d.sessions||[];
  show('sesInfo','মোট session: '+__allSes.length+' — ⚠️ API session list-এ ভাষা দেয় না। ভাষা জানতে প্রতি session-এ "center+ভাষা probe" চালান (trial reservation), তারপর শুধু সবুজ (BN/LOABB) session-এ reschedule করুন।','ok');
  renderSes();
}

async function reveal(i){
  if(!tok()){show('mainMsg','mail/OTP verify করুন আগে','err');return}
  var s=__vis[i]||{};
  var lang=((s.language||'').toUpperCase())||(($('langSel')||{}).value||'').trim()||'LOABB';
  var sid=$('sesTableWrap').querySelectorAll('td.sid')[i].textContent;
  show('mainMsg','session '+i+' reveal হচ্ছে... (ভাষা: '+lang+')','info');
  var d=await post('/api/reveal',{probe_token:probe(),session_id:sid,reservation_id:$('rid').value.trim(),language:lang});
  var cid=d.center_id;
  if(d.ok){
    var cls=(cid===107)?'bogura':'badge';
    var tag=(cid===107)?' BOGURA!':'';
    $('rc'+i).innerHTML='center: <span class="'+cls+'">'+cid+' | '+d.center_name+'</span> '+d.start_tc+tag;
    $('rr'+i).classList.remove('hidden');
    $('rb'+i).style.display='';
    if(d.language_code){
      __vis[i].probedLang=d.language_code;
      var lgCell=document.getElementById('lg'+i);
      if(lgCell){lgCell.textContent=d.language_code;lgCell.className=(String(d.language_code).toUpperCase()==='BN'||String(d.language_code).toUpperCase()==='LOABB')?'lgok':'lgno';}
    }
    var langName='';
    (window.__resCodes||[]).forEach(function(c){if(String(c.iso).toLowerCase()===String(d.language_code||'').toLowerCase())langName=c.name;});
    show('mainMsg','center reveal OK'+(cid===107?' — এটাই Bogura (107)':'')+'\\nএই session-এর আসল ভাষা: '+(d.language_code?d.language_code+(langName?' ('+langName+')':''):'? (জানা যায়নি)')+'\\nএখন এর ভাষা টেবিলে বসে গেছে (সবুজ = bn/বাংলা, লাল = অন্য)\\n(trial auto-release হবে)', (d.language_code?'ok':'warn'));
  }else{
    show('mainMsg','HTTP '+d.code+'\\n'+d.error,'err');
  }
}

async function resched(i){
  var s=__vis[i]||{};
  var known=(s.probedLang||s.language||'').toUpperCase();
  var lang=known||(($('langSel')||{}).value||'').trim().toUpperCase()||'LOABB';
  if(known){
    var isBN=(known==='LOABB'||known==='BN');
    var want=($('langSel')||{}).value||'';
    var wantBN=/LOABB|BN|BENGALI|BANGLA/i.test(want);
    if(want && isBN!==wantBN){
      show('mainMsg','❌ ভাষা মিলছে না: dropdown '+want+' কিন্তু এই session-এর আসল ভাষা '+known+'.\\nভাষা বদলে যাবে — reschedule থামানো হলো।','err');
      return;
    }
  }
  if(!confirm('একবার-ই reschedule হয়। ভাষা: '+(known||'অজানা — probe করেননি')+' — এই session-এ নিশ্চিত?'))return;
  var sid=$('sesTableWrap').querySelectorAll('td.sid')[i].textContent;
  show('mainMsg','reschedule হচ্ছে...','info');
  var d=await post('/api/reschedule',{token:tok(),reservation_id:$('rid').value.trim(),session_id:sid,language:lang});
  if(d.ok){
    var x=d.data;
    var sentIso=((window.__codeToIso||{})[lang]||lang);
    var same=!!x.language_code&&String(x.language_code).toUpperCase()===String(known||sentIso).toUpperCase();
    show('mainMsg','POST HTTP '+d.http+'\\nনতুন center: '+x.center_id+' | '+x.center_name+
      '\\nসময়: '+x.start_tc+' | paid: '+x.paid+
      '\\nভাষা (final): '+x.language_code+(same?' — ঠিক আছে ✓':' ⚠️ বদলে গেছে!' )+
      '\\ncan_reschedule: '+x.can_be_rescheduled,(same?'ok':'err'));
    $('dlBtn').style.display='';
  }else{
    show('mainMsg','HTTP '+d.code+'\\n'+d.error,'err');
  }
}

async function downloadTicket(){
  if(!tok()){show('mainMsg','mail/OTP verify করুন আগে','err');return}
  var id=$('rid').value.trim();
  if(!id){show('mainMsg','reservation id দেন','err');return}
  show('mainMsg','ticket ডাউনলোড হচ্ছে...','info');
  try{
    var t=tok();
    var auth=(/^bearer /i.test(t))?t:('Bearer '+t);
    var resp=await fetch('/api/v1/individual_labor_space/tickets/'+id+'/show_pdf',{headers:{Authorization:auth,Accept:'application/pdf'}});
    if(resp.status===401){show('mainMsg','❌ 401 — token শেষ','err');return}
    if(!resp.ok){show('mainMsg','❌ HTTP '+resp.status,'err');return}
    var blob=await resp.blob();
    var url=URL.createObjectURL(blob);
    var a=document.createElement('a');
    a.href=url;a.download='Appointment_Ticket_'+id+'.pdf';
    document.body.appendChild(a);a.click();a.remove();
    setTimeout(function(){URL.revokeObjectURL(url)},8000);
    show('mainMsg','✅ Ticket download শুরু হয়েছে — '+id,'ok');
  }catch(e){show('mainMsg','❌ error: '+e.message,'err')}
}
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def _ensure_sid(self):
        if getattr(self, "_sid_val", None):
            return self._sid_val
        raw = self.headers.get("Cookie") or ""
        sid = ""
        for part in raw.split(";"):
            part = part.strip()
            if part.startswith("sid="):
                sid = part[4:].strip()
                break
        new = not SID_RE.match(sid)
        if new:
            sid = secrets.token_urlsafe(24)
        self._sid_val = sid
        self._new_cookie = new
        with STATE_LOCK:
            _prune_sessions()
            st = SESSIONS.get(sid)
            if st is None:
                st = _new_state()
                SESSIONS[sid] = st
            else:
                st["_t"] = time.time()
        self._state = st
        return sid

    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        if getattr(self, "_new_cookie", False):
            self.send_header("Set-Cookie", "sid=%s; Path=/; HttpOnly; SameSite=Lax; Max-Age=2592000" % self._sid_val)
            self._new_cookie = False
        self.end_headers()
        try:
            self.wfile.write(body)
        except Exception:
            pass

    def _serve_html(self):
        data = HTML.encode("utf-8")
        self._send(200, data, "text/html; charset=utf-8")

    def _serve_reschedule(self):
        data = RS_HTML.replace("TOKEN_MAIN", "").replace("TOKEN_PROBE", "").encode("utf-8")
        self._send(200, data, "text/html; charset=utf-8")

    def _proxy(self):
        target = API_BASE + self.path
        headers = {
            "User-Agent": self.headers.get("User-Agent") or "Mozilla/5.0",
            "Accept": self.headers.get("Accept") or "application/json",
        }
        auth = self.headers.get("Authorization")
        if auth:
            headers["Authorization"] = auth
        length = int(self.headers.get("Content-Length", 0) or 0)
        body = self.rfile.read(length) if length else None
        if body and self.headers.get("Content-Type"):
            headers["Content-Type"] = self.headers.get("Content-Type")
        req = urllib.request.Request(target, data=body, headers=headers, method=self.command)
        last = None
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=90) as resp:
                    data = resp.read()
                    ctype = resp.headers.get("Content-Type", "application/json")
                    self._send(resp.status, data, ctype or "application/json")
                    return
            except urllib.error.HTTPError as e:
                self._send(e.code, e.read(), "application/json")
                return
            except Exception as e:
                last = e
                time.sleep(2 + 4 * attempt)
        msg = json.dumps({"error": "সংযোগ ব্যর্থ (3 বার চেষ্টা): %s" % last}).encode()
        self._send(502, msg, "application/json")

    def do_GET(self):
        if self.path in ("/health", "/healthz"):
            self._send(200, b'{"ok":true,"service":"booking-anun"}', "application/json")
            return
        if self.path == "/ping":
            self._send(200, b'{"ok":true,"msg":"reschedule TTC online server OK"}', "application/json")
            return
        self._ensure_sid()
        if self.path in ("/", "/index.html"):
            self._serve_html()
        elif self.path.split("?")[0] == "/reschedule":
            self._serve_reschedule()
        elif self.path.startswith("/api/"):
            self._proxy()
        else:
            self._send(404, b'{"error":"not found"}', "application/json")

    def do_POST(self):
        self._ensure_sid()
        if self.path == "/api/cities":
            d = self._read_json()
            code, data = rs_api(d.get("token", ""), "visitor_space/test_centers?country_id=78&per_page=1000")
            code2, data2 = rs_api(d.get("token", ""), "visitor_space/test_centers?country_id=78&per_page=1000&page=2")
            all_centers = []
            if isinstance(data, dict):
                all_centers += (data.get("test_centers") or data.get("data") or [])
            if isinstance(data2, dict):
                all_centers += (data2.get("test_centers") or data2.get("data") or [])
            if all_centers:
                cities = sorted(set((c.get("test_center_city") or c.get("city") or "") for c in all_centers if (c.get("test_center_city") or c.get("city"))))
                self._send(200, json.dumps({"ok": True, "cities": cities}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code, "error": data}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/myres":
            d = self._read_json()
            code, data = rs_api(d.get("token", ""), "individual_labor_space/exam_reservations?per_page=100")
            if isinstance(data, dict):
                arr = data.get("exam_reservations") or data.get("reservations") or data.get("data") or []
                if not isinstance(arr, list):
                    arr = []
                out = []
                for x in arr:
                    tc = x.get("test_center") or {}
                    es = x.get("exam_session") or {}
                    out.append({
                        "id": x.get("id"),
                        "status": x.get("reservation_status") or x.get("status"),
                        "paid": x.get("paid"),
                        "can_be_rescheduled": x.get("can_be_rescheduled"),
                        "center_id": tc.get("test_center_id"),
                        "center_name": tc.get("test_center_name") or tc.get("name"),
                        "start_tc": es.get("start_at_in_tc_time_zone"),
                    })
                self._send(200, json.dumps({"ok": True, "reservations": out}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code, "error": data}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/reservation":
            d = self._read_json()
            code, data = rs_api(d.get("token", ""), "individual_labor_space/exam_reservations/" + str(d.get("reservation_id")))
            if isinstance(data, dict) and data.get("id"):
                es = data.get("exam_session") or {}
                tc = data.get("test_center") or {}
                cat = data.get("category") or {}
                occ = data.get("occupation") or {}
                st = self._state
                st["occupation_id"] = occ.get("id")
                st["category_id"] = cat.get("id")
                st["reservation_id"] = data.get("id")
                codes = []
                for c in (cat.get("exam_engine_codes") or []):
                    codes.append({"code": c.get("code"), "language_code": c.get("language_code"),
                                  "english_name": c.get("english_name"), "arabic_name": c.get("arabic_name")})
                self._send(200, json.dumps({"ok": True, "data": {
                    "id": data.get("id"),
                    "status": data.get("reservation_status") or data.get("status"),
                    "paid": data.get("paid"),
                    "language_code": data.get("language_code"),
                    "category": cat.get("id"),
                    "occupation": occ.get("id"),
                    "session_id": es.get("id"),
                    "start_tc": es.get("start_at_in_tc_time_zone"),
                    "center_id": tc.get("test_center_id"),
                    "center_name": tc.get("test_center_name"),
                    "can_be_rescheduled": data.get("can_be_rescheduled"),
                    "exam_engine_codes": codes,
                }}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code, "error": data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/lang":
            d = self._read_json()
            if not self._state.get("occupation_id"):
                self._send(200, json.dumps({"ok": False, "error": "age 'reservation দাও' button e click korun (occupation info nai)"}, ensure_ascii=False).encode("utf-8"), "application/json")
                return
            q = urllib.parse.urlencode({"country_id": d.get("country_id") or 78, "per_page": 1000})
            code, data = rs_api(d.get("token", ""), "individual_labor_space/occupations?" + q)
            if not (isinstance(data, dict) and data.get("occupations")):
                self._send(200, json.dumps({"ok": False, "code": code, "error": data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)}, ensure_ascii=False).encode("utf-8"), "application/json")
                return
            langs = []
            for o in data.get("occupations") or []:
                if str(o.get("occupation_id")) == str(self._state.get("occupation_id")):
                    for c in (o.get("category") or {}).get("prometric_codes") or []:
                        langs.append({"code": c.get("code"), "english_name": c.get("english_name"),
                                      "arabic_name": c.get("arabic_name"), "active": c.get("is_active")})
                    break
            self._send(200, json.dumps({"ok": True, "languages": langs}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/sessions":
            d = self._read_json()
            if not self._state.get("reservation_id"):
                self._send(200, json.dumps({"ok": False, "error": "age 'reservation দাও' button e click korun (reservation load hoyni)"}, ensure_ascii=False).encode("utf-8"), "application/json")
                return
            q = urllib.parse.urlencode({
                "reservation_id": d.get("reservation_id"),
                "category_id": d.get("category_id") or self._state.get("category_id") or "",
                "city": d.get("city"),
                "exam_date": d.get("date"),
                "available_seats": "greater_than::0",
                "per_page": 100,
            })
            code, data = rs_api(d.get("token", ""), "individual_labor_space/exam_sessions?" + q)
            if isinstance(data, dict):
                arr = data.get("exam_sessions") or []
                out = []
                for s in arr:
                    lang = s.get("language_code") or s.get("prometric_code") or s.get("languageCode") or s.get("prometricCode") or ""
                    out.append({"id": s.get("id"), "test_center": s.get("test_center"), "status": s.get("status"), "language": lang})
                self._send(200, json.dumps({"ok": True, "sessions": out}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code, "error": data}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/save-token":
            # Online: টোকেন সার্ভারের মেমোরিতে শুধু এই ব্রাউজার-সেশনের জন্য রাখা হয়।
            # কোনো ফাইলে লেখা হয় না, তাই এক ইউজারের টোকেন অন্য ইউজার পায় না।
            try:
                d = self._read_json()
                tok = (d.get("token") or "").strip()
                if not tok:
                    self._send(200, json.dumps({"ok": False, "error": "token খালি"}, ensure_ascii=False).encode("utf-8"), "application/json")
                    return
                with STATE_LOCK:
                    self._state["token"] = tok
                    self._state["_t"] = time.time()
                self._send(200, json.dumps({"ok": True, "chars": len(tok), "online": True}, ensure_ascii=False).encode("utf-8"), "application/json")
            except Exception as e:
                self._send(200, json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/reveal":
            d = self._read_json()
            if not self._state.get("occupation_id"):
                self._send(200, json.dumps({"ok": False, "error": "age 'reservation দাও' button e click korun (occupation info nai)"}, ensure_ascii=False).encode("utf-8"), "application/json")
                return
            body = {
                "exam_session_id": d.get("session_id"),
                "occupation_id": self._state.get("occupation_id") or d.get("occupation_id"),
                "language_code": d.get("language") or "LOABB",
                "duration": None,
                "start_at": None,
                "methodology": "in_person",
            }
            code, data = rs_api(d.get("probe_token") or d.get("token", ""), "individual_labor_space/exam_reservations", "POST", body, 60)
            if isinstance(data, dict) and data.get("test_center"):
                tc = data.get("test_center") or {}
                es = data.get("exam_session") or {}
                self._send(200, json.dumps({"ok": True, "center_id": tc.get("test_center_id"),
                                            "center_name": tc.get("test_center_name"),
                                            "center_city": tc.get("test_center_city"),
                                            "language_code": data.get("language_code") or (data.get("reservation") or {}).get("language_code"),
                                            "start_tc": es.get("start_at_in_tc_time_zone")}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code, "error": data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path == "/api/reschedule":
            d = self._read_json()
            body = {"id": int(d.get("reservation_id")), "exam_session_id": d.get("session_id"), "language_code": d.get("language") or "LOABB"}
            code, data = rs_api(d.get("token", ""), "individual_labor_space/exam_reservations/" + str(d.get("reservation_id")) + "/reschedule", "POST", body, 60)
            if not (isinstance(data, dict) and data.get("id")):
                self._send(200, json.dumps({"ok": False, "code": code, "error": data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)}, ensure_ascii=False).encode("utf-8"), "application/json")
                return
            time.sleep(2)
            code2, data2 = rs_api(d.get("token", ""), "individual_labor_space/exam_reservations/" + str(d.get("reservation_id")))
            if isinstance(data2, dict):
                tc = data2.get("test_center") or {}
                es = data2.get("exam_session") or {}
                self._send(200, json.dumps({"ok": True, "http": code, "data": {
                    "id": data2.get("id"),
                    "status": data2.get("reservation_status") or data2.get("status"),
                    "paid": data2.get("paid"),
                    "language_code": data2.get("language_code"),
                    "center_id": tc.get("test_center_id"),
                    "center_name": tc.get("test_center_name"),
                    "start_tc": es.get("start_at_in_tc_time_zone"),
                    "can_be_rescheduled": data2.get("can_be_rescheduled"),
                }}, ensure_ascii=False).encode("utf-8"), "application/json")
            else:
                self._send(200, json.dumps({"ok": False, "code": code2, "error": data2}, ensure_ascii=False).encode("utf-8"), "application/json")
            return

        if self.path.startswith("/api/"):
            self._proxy()
        else:
            self._send(404, b'{"error":"not found"}', "application/json")

    def _read_json(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            n = 0
        raw = self.rfile.read(n) if n else b"{}"
        try:
            return json.loads(raw.decode("utf-8", "replace"))
        except Exception:
            return {}

def main():
    server = None
    last_err = None
    for _ in range(3):
        try:
            server = http.server.ThreadingHTTPServer((BIND_HOST, PORT), Handler)
            server.daemon_threads = True
            break
        except OSError as e:
            last_err = e
            time.sleep(1)
    if server is None:
        print("Could not start on %s:%s -> %s" % (BIND_HOST, PORT, last_err))
        raise SystemExit(1)
    print("Booking Anun ONLINE running on %s:%s (health: /health)" % (BIND_HOST, PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")

if __name__ == "__main__":
    main()

