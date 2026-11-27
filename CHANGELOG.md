# CHANGELOG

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
