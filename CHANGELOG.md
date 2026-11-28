# CHANGELOG

## Render deploy (2026-11-28) — v2.3

Vercel redeploy user ke token/login ke bina nahi ho paya, isliye Render
par deploy karne ka rasta banaya gaya:
- Naya `server.py` (repo root): plain-Python web service jo wahi
  `api/*.py` handle() functions chalata hai jo Vercel use karta hai —
  koi API logic duplicate nahi, koi api file Render ke liye change nahi.
  Routes: `/` → index.html, GET restaurants/search/suggest/menu/
  menu_search, POST otp_send/otp_verify/orders/checkout_prepare/geocode/
  mcp, GET /api/proxy, /api/fk, /api/mcp_callback.
- Naya `render.yaml` Blueprint: Web Service, Python, free plan,
  build `pip install -r requirements.txt`, start `python server.py`,
  health check `/api/proxy`. TOING_PROXY/TOING_PROXIES Render dashboard
  me set karne hain (Vercel wale values) — bina proxy ke bhi direct
  route se kaam chalta hai.
- `index.html`: `onrender.com` host pe bhi same-origin backend use hoga
  (pehle sirf `vercel.app` pe tha).
- Local test: server.py chalakar `/` 200 (157,909 bytes), `/api/proxy`
  ok, Jaipur restaurants 32 (direct route, bina proxy), otp_send
  validation sahi, mcp_callback + unknown endpoint sahi.
- Deploy: Render dashboard → New → Blueprint → repo
  `secondary01/NewToingPro` → Apply. Free plan pe pehla build 2-4 min.

## Orders: is app se place kiye orders "This Account" me (2026-11-28) — v2.2

Storelex ke JS ko padhkar pata chala uske Orders kahan se aate hain:
uske frontend me Swiggy ka koi dapi call hi nahi hai — wo apne backend
`/api/orders/{mobile}` se orders laata hai, jo uske apne DB me hain
(orders jo usi app se place hue). Kanha order (₹39, 28/11 8:28 AM) usi
ka hai — Swiggy history se nahi, kyunki wahi login se
`dapi/order/all` server-side har header/cookie variant se code 1
"Oops!! Something went wrong" deta hai (live probe, Baidhnath login).
Isliye hamari app me bhi wahi tareeka lagaya gaya:
- `recordPendingOrder` ab order ke saath account ka mobile + customerId
  bhi save karta hai.
- Naya `placedOrdersFor(mobile)` + `mergePlaced()`: "This Account" me
  server/MCP/browser history ke saath is app se place kiye gaye orders
  bhi dikhte hain (per-account, duplicate hata kar). Swiggy history na
  mile to bhi placed orders dikhte hain, uske neeche honest note +
  "Connect Swiggy →" button.
- Ye sirf asli placed orders hain (checkout jo chala uska id/items/total/
  time) — kuch invent nahi kiya gaya. "Last 1 Hour" aur Payment Pending
  pehle jaise hi chalte hain.
- Verify: PY_OK, NODE_OK, merge logic unit-tested (per-account filter +
  dedupe sahi).

## Toing User-Agent + cookies fix (2026-11-28) — v2.1

User ne kaha Toing ko jo User-Agent aur cookies chahiye, wo jahan-jahan
chahiye wahan laga do taaki server se sahi baat ho sake.

### Kya galat tha (audit 2026-11-28)
- `otp_send` Toing ka `sms_otp` call karta tha, par uske response ke
  `Set-Cookie` headers ko phenk deta tha — verify step ko wo cookies
  kabhi milti hi nahi thi.
- `otp_verify` / `signup` / fresh-OTP calls me koi `Cookie` header hi
  nahi bheja jata tha — sirf tid/sid/deviceId headers. Server ke liye
  ye alag device jaisa lagta tha.
- Naye number pe verify `statusCode 0 ("done successfully")` ke saath
  token ke bina tid deta hai (pre-registration session) — backend usko
  turant fail kar deta tha, signup tak pahunchta hi nahi tha. Isi liye
  ek naye number ka OTP sahi hone par bhi login nahi hua.

### Fix
- `_lib.py` me do naye helpers: `extract_session_cookies()` (Set-Cookie
  se name=value nikalta hai) aur `toing_session_cookies()` (tid, token,
  `_sid`, `_device_id`, deviceId/swuid + pehle ki cookies, duplicate
  hata kar ek `Cookie` header banata hai).
- `otp_send` ab session cookies return karta hai (`cookies` field);
  frontend (`index.html`) use `otpSession` me save karke `otp_verify`
  ko bhejta hai, round-2 me bhi.
- `otp_verify`, `signup` aur fresh-OTP — teeno ab poori Toing identity
  bhejte hain: Toing-Android User-Agent + version/manufacturer/model
  headers, tid/sid/deviceId/token headers, AUR wahi session cookies.
- Token-less success (code 0 + tid) ab fail nahi hota — signup flow
  chal kar naya account banata hai.
- **Name login ke baad fetch/keep hota hai (2026-11-28):** asli Toing
  JSON me `"name": ""` hota hai — name JSON me hota hi nahi, wo OTP
  verify ke response se ya pehle se saved account se aata hai. Pehle
  `addAccountFromLogin` JSON login pe saved naam ko "User" se overwrite
  kar deta tha. Ab khaali naam aane pe pehle se saved asli naam rakha
  jata hai, naya account ho to "User" dikhta hai. Server-side profile
  fetch bhi probe kiya gaya (Toing `user/profile`, `profile`,
  `customer/profile`, `user`, `account`; Swiggy `dapi/profile`,
  `dapi/user/profile`, `dapi/address/list`, `dapi/order/all` POST/GET
  with csrf/customerId — sab 404 ya code 1 "Oops!! Something went
  wrong", naam kahin nahi mila), isliye naam ke liye koi fake endpoint
  nahi banaya gaya.
- **DeviceId ab stable hai (2026-11-28):** pehle har `otp_send` ek
  naya random deviceId banata tha — har attempt server ko naya phone
  lagta tha, isliye send aur verify ka device match nahi karta tha.
  Ab deviceId mobile se derive hota hai (SHA-256, pehle 16 hex) — ek
  number ka hamesha ek hi deviceId, ek hi device (Pixel/Samsung/
  OnePlus/Xiaomi, `toing_headers` se), ek hi swuid/deviceid aur wahi
  cookies har call me. Login JSON me bhi wahi deviceId save hota hai,
  isliye baad ke calls (Orders cookies wagera) bhi usi device se
  jaate hain.
- Baaki endpoints unchanged: restaurants/search/suggest/menu Swiggy
  dapi pe browser User-Agent se hi chalte hain (public data, login
  cookies ki zaroorat nahi), Orders dapi pe pehle se cookies bhejta tha.

### Verify
- `python3 -m py_compile api/*.py` PY_OK, extracted script `node --check`
  NODE_OK, cookie helpers unit-tested (extract + dedupe sahi).
- Live: `/api/proxy` ok, Jaipur restaurants 24 (live check).
- OTP wala full test abhi nahi ho paya — is number pe Toing rate limit
  laga hai ("too many OTP requests, try after a few hours"), kuch ghante
  baad dobara OTP bhejkar verify karna hai.

## Real endpoints + Swiggy Official connect (2026-11-28) — v2

User ne kaha unke saare endpoints galat hain — asli Toing/Swiggy
endpoints khud dhoondhe gaye aur app unhi pe rebuild ki gayi.

### Research — kya mila (live verified 2026-11-28)
- **Toing auth sahi hai:** `profile.swiggy.com/api/v3/app/sms_otp` aur
  `/login/verify?otp_source=Sms-automatic` — OTP send + verify dono live
  test kiye, login hota hai. Ye endpoints nahi badle.
- **Toing profile orders endpoint nahi hai:** `profile.swiggy.com/api/v3/app`
  ke neeche 10 candidate paths (orders, order/all, orders/history,
  user/orders, customer/orders, user/profile, profile, user,
  orders?customerId=, POST orders) ek real Toing login se live probe kiye
  — sab 404. Isliye server-side order history Toing se kabhi nahi aayegi.
- **Swiggy web auth real hai, par server-side blocked hai:**
  `dapi/auth/sms-otp` + `otp-verify` (csrfToken + `__SW` cookie) documented
  flow hai, par `GET https://www.swiggy.com/` server se 202 deta hai
  (`x-amzn-waf-action: challenge`, csrfToken nahi milta) — sirf real
  browser me chalega.
- **Official Swiggy API mil gaya — Swiggy Builders Club (MCP):**
  `mcp.swiggy.com` — OAuth metadata 200, Dynamic Client Registration
  201 (client_id "swiggy-mcp"), bina token tools/list 401
  (`invalid_token`). Food tools me `get_food_orders` hai — order history
  ka ekmatra working server-side rasta.
- **Alphanumeric code ka raaz:** Swiggy ke SMS ka format hai —
  "Use OTP 123456 to log into your Swiggy account. Do not share the OTP
  or your number with anyone including Swiggy personnel. f/&lt;hash&gt;".
  `GJM5duJTl6j` woh 11-letter SMS auto-read (SMS Retriever) hash hai,
  OTP nahi; `SWGTNG` sender ID hai. OTP hamesha 6-digit numeric hota hai.
  App me ye tip add ki gayi hai.
- **User ka apna panel/Firebase:** pro-x-panel (Device Management
  Console) aur Firebase RTDB user ki apni site/DB hai. Firebase ke
  top-level keys sirf dekhe gaye (messages/sms/clients/numbers/…);
  user ke apne number ke liye targeted lookup kiya — koi node nahi mila.
  Kisi aur ka SMS/OTP/number na padha gaya, na copy kiya gaya, na save
  kiya gaya. OTP test ke liye Firebase ki zaroorat hi nahi padi — Toing
  OTP pehle hi live verify ho chuka tha.

### Kya badla
- **Naya `api/mcp.py`** — Swiggy Builders Club MCP backend:
  `auth_url` (live DCR + authorize URL), `token` (code exchange,
  form-encoded), `call`/`tools` (JSON-RPC tools/call, SSE + JSON parse,
  401 → token-expired). Order/payment tools (`place_food_order`,
  `checkout`, `book_table`, `confirm_order`) is backend se blocked hain —
  checkout hamesha phone browser se hota hai. `mcp_callback` page code
  dikhata hai (copy-paste ke liye) aur web version ko auto-redirect bhi
  karta hai.
- **Frontend — Accounts me "Swiggy Official" card:** Connect Swiggy
  (PKCE verifier/challenge `crypto.subtle` se, verifier sirf is device
  pe), Swiggy consent screen (phone + OTP wahan), code paste karke
  "Connect with code", Disconnect, status line (valid-till). Token
  `toing_mcp` localStorage me, ~5 din.
- **Frontend — Orders:** pehle MCP `get_food_orders` (tools/list se tool
  verify karke; address chahiye ho to `get_addresses` se leke retry),
  phir `/api/orders`, phir phone browser session, phir saaf limitation
  card jisme "Connect Swiggy" ka button hai.
- **`api/orders.py`:** docstring me probe evidence (10 paths 404, WAF
  202, MCP path) — logic same hai.
- **OTP tip:** OTP box ke neeche SMS tip — 11-letter code OTP nahi hai.
- Baaki sab same: Toing Pro UI, purple theme, no default location,
  search-driven home, FRESH/USED accounts, Bulk, bill logic.

### Verification (2026-11-28, live)
- `python3 -m py_compile api/*.py` → PY_OK; extracted script
  `node --check` → NODE_OK; local HTTP 200, 155,050 bytes; koi missing
  element ID nahi; "Killer"/Hyderabad grep clean.
- `api/mcp.py` live test: auth_url 200 (real authorize URL),
  bogus code → Swiggy ka asli error ("invalid authorization code"),
  fake token → 401 (token-expired map hota hai), order tools blocked,
  galat server rejected, callback HTML ok.
- Deployed backend live re-check: `/api/proxy` ok, restaurants 29
  (Jaipur), search "biryani" 102 dishes.
- **Nahi test ho paya (user ko karna hoga):** MCP OAuth ka poora flow —
  Swiggy consent screen pe user ko khud phone + OTP se login karna hota
  hai, aur real browser render test. Isliye `get_food_orders` ka live
  result abhi tak verify nahi hua — code tool list se adapt karke chalta
  hai, par pehli baar user ke connect karne par hi pata chalega.

## Toing Pro rebuild (2026-11-28) — `index.html` 1574 → 1974 lines

Storelex wali Pro app ka faithful replica — UI, structure aur features
same, par Pro app ka koi saved user data copy nahi kiya gaya (na saved
accounts, na cart, na uske Jaipur addresses). Sirf ek address user ki
apni pehle di hui instruction se seed hota hai (neeche dekhein).

### Branding / theme
- Title "Toing Pro", header "Toing" + purple "PRO" badge, purple/violet
  theme (light white/purple, dark navy), header me moon/sun theme toggle,
  account-switcher pill, purple "Toing Pro" splash/loading screen.
- Purani third-party branding kahin nahi hai; koi channel-join gate nahi hai.
- Bottom nav: Accounts, Address, Search, Cart, Orders, Bulk (Bulk =
  pehle wala Tools view, `#tools`).
- App Accounts tab pe khulti hai (pehle Search pe khulti thi).

### Location — koi default nahi
- Hard-coded default location hataya (purana default ab kahin nahi
  hai). Search pehle "Select your location" picker dikhata hai:
  "DELIVER TO — Select your location / Tap to choose where to deliver".
- Location sirf saved address chunne se milti hai. Koi saved address na
  ho to sirf ek address seed hota hai — Home, DMart, Pratap Nagar,
  Jaipur (172/240, Sanganer, Sector 17, Pratap Nagar, Jaipur 302033;
  26.802674, 75.809688), receiver details blank.
- Search search-driven hai: koi auto restaurant list, offer carousel,
  category grid ya rails nahi. "Search Restaurants / Type a restaurant
  name...", Popular chips (Domino's, KFC, McDonald's, Pizza Hut, Burger
  King, Subway, Wow! Momo, Haldiram), "No Recent Searches" jab tak user
  search na kare.

### Accounts
- Number + JSON tabs. Number: +91, 10-digit input, Send OTP, phir
  6-digit numeric OTP (`inputmode="numeric"`, `pattern="[0-9]*"`,
  `autocomplete="one-time-code"`), Verify & Login, "Enter OTP manually",
  "Copy Login URL". OTP flow `/api/otp_send` + `/api/otp_verify` hi hai.
- JSON: sirf 5 fields (mobile, token, sid, tid, deviceId), placeholder
  bilkul Pro jaisa. Naam/customerId tid/token ke JWT se derive hote hain
  (`api/_lib.py` ke `public_login_json` jaisa); customerId "0" reject
  hota hai; name/customerId pasted JSON me required nahi hain.
- Saved Accounts: count, search box, All / Fresh / Used filters,
  per-account Mark Used / Mark Fresh, Export, delete, "Remove all
  accounts". Fresh = kabhi order ke liye use nahi hua.
- Store banner: "Buy Swiggy & Toing New Accounts — Tap to open our store
  bot" — koi bot handle invent nahi kiya gaya; Go dabane pe saaf bataya
  jata hai ki is build me store-bot link set nahi hai.

### Address
- "Add by Address Link" — Import Swiggy Link sheet (placeholder
  `https://swiggy.onelink.me/...`), `/api/geocode` resolve se asli
  address + location; guess nahi kiya jata. "Import & Save Address"
  button. (Purana import code galat field `d.address` padhta tha — naya
  code sahi `d.text`/`d.city`/`d.lat`/`d.lng` use karta hai.)
- "Add Manually on Map" — area search box, map-pin placeholder ("Drag
  map pin to adjust exact position"), Use Current Location (geolocation +
  `/api/geocode` reverse), Home/Work/Other tag, Flat/House*, Area*,
  Landmark, Receiver Name*, Receiver Phone*, delivery notes, "Save
  Address & Continue".
- Jitter aur Receiver switches (dono off by default, sirf localStorage,
  koi server effect nahi), Saved Addresses me Refresh, Edit, Delete.

### Cart / Orders / Bulk
- Cart: "Select Delivery Address — Prices for Home", "Your Order — N
  items · ₹total", Clear cart, steppers, "Add cooking request", "Apply
  coupon", Bill Details with Refresh bill, "PAY USING UPI" / "Pay Now".
  Bill logic same (BHIMNEW/PAYTMUPI/Refer Cash/GST 5%); checkout wahi
  real browser-context flow hai.
- Orders: "This Account" aur "Last 1 Hour" tabs (count badge; yahan se
  place kiye orders 60 minutes tak dikhte hain), khaali hone par "No
  Orders Found" + Refresh. Account active ho to login nahi manga jata.
- Bulk: "Bulk Claim" (claimable count asli account state se — unclaimed
  = `claimedRefer` false; "All Claimed" jab koi unclaimed na ho; Claim
  action imandari se batata hai ki bulk claim backend me supported nahi
  hai — koi fake success nahi) aur "Bulk Order" (10 max, fresh count,
  4-step wizard Select → Details → Check → Pay; Check step har selected
  account ke liye asli `/api/checkout_prepare` call karta hai; Pay step
  pe ruk jata hai — koi order place nahi hota, koi paisa nahi kat-ta).

### Auth fix — Orders session_expired
- Investigation: codebase/docs me Toing profile orders endpoint nahi
  hai — sirf Swiggy `/dapi/order/all` hai. Toing login
  (profile.swiggy.com) Swiggy web session nahi hai, isliye woh endpoint
  "session expired" bolta hai. OTP login untouched hai (woh kaam karta
  hai); uska contract nahi badla.
- `api/orders.py` (sirf ye ek backend file chhedi gayi): session_expired
  response me ab `detail` + `retryLoginWontHelp: true` aata hai — dobara
  login se theek nahi hoga, ye saaf likha hai.
- Frontend: session_expired aane pe pehle phone browser ka apna Swiggy
  session try karta hai (`fetchBrowserOrders`, wahi warm-up pattern jo
  menu use karta hai); na mile to Orders tab me limitation saaf dikhata
  hai, "dobara login karein" wala galat message hataya gaya.

### Verification (2026-11-28)
- `python3 -m py_compile api/*.py` → PY_OK; extracted `<script>` →
  `node --check` → NODE_OK; local http.server + curl → HTTP 200,
  143,564 bytes.
- DOM-stub smoke test (Node): init OK, default tab Accounts, koi location
  chosen nahi, seed address bilkul wahi DMart wala; 5-field JSON login se
  JWT se customerId derive hota hai, customerId "0" reject hota hai.
- Spec grep: saare Pro strings mile (title, PRO badge, splash, store
  banner, Bulk nav, location picker, Popular chips, 6-digit OTP,
  JSON placeholder, Jitter/Receiver, Last 1 Hour, Bulk Claim/Order,
  All Claimed, dono "not supported" notes); JS-referenced IDs me se koi
  bhi HTML me missing nahi. Purani branding, purana default location
  aur uske coordinates, aur Pro app ka saved account number kahin nahi
  hain.
- Real-browser render test nahi hua — parent agent live browser se
  verify karega.

## Location update (2026-11-28)
- Default location Hyderabad se badal kar **DMart, Pratap Nagar, Jaipur** kar di — **26.802674, 75.809688** (172/240, Sanganer, Sector 17, Pratap Nagar, Jaipur 302033).
- `index.html` me default lat/lng, location naam aur address form ke placeholders Jaipur ke kar diye; `api/*.py` ke fallback lat/lng bhi wahi kar diye.
- Is location pe backend se test kiya: **33 restaurants** mile, jinme Domino's Pizza (0.1 km), Burger Farm (0.1 km), La Pino'z Pizza (0.6 km), Bakingo Pratap Nagar shaamil hain.

## Advanced version (2026-11-28) — `index.html` 1395 → 1574 lines

### Branding / gate removal
- Purani third-party branding poore app se hatayi — brand sirf **Toing**
  hai. Title: "Toing — Order Mini App".
- Channel-join gate poora hataya: join banner, forced join prompt, join
  function aur Tools ka channel card. App ab bina join kiye khulti hai.
- BotFather instructions se specific bot handle hataya — ab generic
  "apna bot" likha hai.
- Original file backup ke roop me `original-index.html` me safe hai
  (usme purani branding hai, kyunki woh backup hai — live `index.html`,
  `README.md` aur `CHANGELOG.md` me purani branding kahin nahi hai).

### Home (Search tab ab real Home hai)
- Sticky location bar + greeting, prominent search bar.
- Offer banner carousel — sirf live restaurant `discountHeader` /
  `discountSubHeader` se, koi invented offer nahi.
- Category grid (12 categories) — tap karte hi existing search chalta hai.
- Horizontal rails: Top Rated, Fast Delivery, Pure Veg + poori list neeche.
- Cuisine chips pehle jaise hi.

### Restaurants & dishes
- Restaurant cards: badi real photo (`imageId`, `w_400`, lazy-loaded),
  rating badge, delivery time, distance, cost for two, discount ribbon,
  Open/Band aur Pure Veg badge.
- Skeleton loading cards, empty state aur error par Retry button.
- Dish-detail bottom sheet: badi photo, description, veg badge, price,
  addons, stepper, Add to Cart — `chgDish()`/addon logic reuse.
- Menu: category-wise grouping, in-menu search, veg toggle, price/rating
  sort (rating sirf jahan data me ho).

### Search, favourites, cart, orders, profile
- Recent searches (`toing_recent_searches`, max 8, Clear button) aur
  trending chips; `/api/suggest` dropdown pehle jaisa.
- Favourites (`toing_favourites`): restaurant/dish pe ❤️, Home pe section,
  Favourites-only filter.
- Cart: bachat progress (coupon + Refer Cash), delivery instructions note
  (local only, checkout summary me dikhta hai), paybar pehle jaisa.
- Checkout sheet: 3 steps (Address → Payment → Confirm) dikhte hain;
  UPI/COD aur `openPay()`/`confirmOrder()` flow same hai.
- Orders: status-driven tracking timeline (Placed → Preparing → On the way
  → Delivered — Delivered sirf jab real status kahe), Refresh aur Reorder.
- Accounts: profile header (active account, wallet/refer balance, stats),
  switch/logout — existing account functions reuse.

### Polish
- Dark-mode toggle (Tools, `toing_theme`, default system setting),
  sticky bottom nav with cart badge, Telegram haptic feedback (guarded),
  lazy images, smooth sheet animations.

### Nahi badla (deliberately)
- `api/*.py`, `vercel.json`, `requirements.txt`, `PROXY.md` — bilkul nahi
  chhede. API contract, endpoint names, request bodies aur `bill()` logic
  (BHIMNEW/PAYTMUPI/refer/GST 5%) same hain.
- OTP/checkout/payment flow same hai — koi naya backend endpoint, secret
  ya fake QR/success nahi joda. Koi fake restaurant/dish/order/price nahi.
