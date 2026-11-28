# Toing Pro — Order Mini App

Telegram Mini App jisse aap Toing/Swiggy se real food order kar sakte hain —
real restaurants, real dishes, real OTP login aur real UPI/COD checkout.
Koi demo, sample ya fake data nahi hai: jo kuch dikhta hai, woh backend
(`/api/*`) se aaye asli data se dikhta hai.

Ye **Toing Pro** build hai — storelex wali Pro app jaisi hi UI aur
structure: purple theme, Accounts pe landing, location picker, search-driven
restaurants, Fresh/Used account management aur Bulk tab. Pro app ke saved
accounts, cart ya addresses isme copy **nahi** kiye gaye hain — sirf UI,
structure aur features replicate kiye gaye hain.

## Features

- **Splash + header** — purple "Toing Pro" splash, header me Toing + PRO
  badge, theme toggle (moon/sun) aur account-switcher pill.
- **Accounts** — Number aur JSON tabs. Number: +91, 10-digit input, Send
  OTP, phir 6-digit numeric OTP field (`inputmode="numeric"`,
  `autocomplete="one-time-code"`), Verify & Login, "Enter OTP manually"
  aur "Copy Login URL". JSON: sirf 5 fields —
  `{"mobile": "9876543210", "token": "xxxxx", "sid": "xxxxx", "tid": "xxxxx", "deviceId": "xxxxx"}`
  — naam aur customerId tid/token ke JWT se khud nikal liye jate hain;
  customerId "0" wala session accept nahi hota. Saved Accounts list me
  search box, All / Fresh / Used filters, per-account Mark Used / Mark
  Fresh, Export, delete aur "Remove all accounts". Upar store banner hai
  ("Buy Swiggy & Toing New Accounts") — is build me uska koi store-bot
  link set nahi hai, isliye Go dabane pe wahi saaf bataya jata hai.
- **Location (koi default nahi)** — Search kholte hi "Select your
  location" picker aata hai: "DELIVER TO — Select your location / Tap to
  choose where to deliver". Location sirf saved address chunne se milti
  hai. Pehli baar koi saved address na ho to ek address seed hota hai —
  Home, DMart, Pratap Nagar, Jaipur (172/240, Sanganer, Sector 17,
  Pratap Nagar, Jaipur 302033; 26.802674, 75.809688) — receiver details
  blank hain, user Edit se bhar sakta hai.
- **Search (search-driven)** — koi auto restaurant list nahi. "Search
  Restaurants / Type a restaurant name...", Popular Restaurants chips
  (Domino's, KFC, McDonald's, Pizza Hut, Burger King, Subway, Wow! Momo,
  Haldiram — tap karte hi asli search chalta hai), "No Recent Searches"
  jab tak user search na kare, `/api/suggest` dropdown, veg-only aur
  rating/fast/pure-veg filters, sorting.
- **Menu & dish detail** — sticky category chips, in-menu search, veg
  toggle, dishes category-wise grouped, price/rating sort (rating sirf
  jahan data me ho), dish pe tap karte hi bottom sheet: badi photo,
  description, veg badge, price, addons, quantity stepper aur Add to Cart.
- **Address** — "Add by Address Link" (Swiggy share link paste karein,
  `https://swiggy.onelink.me/...` — `/api/geocode` se asli address +
  location nikala jata hai, guess nahi kiya jata) aur "Add Manually on
  Map" (area search, map-pin placeholder, Use Current Location +
  reverse geocode, Home/Work/Other tag, Flat/House*, Area/Street*,
  Landmark, Receiver Name*, Receiver Phone*, delivery notes). Jitter aur
  Receiver switches sirf is device pe hain (local only, koi server
  effect nahi). Saved Addresses me Refresh, Edit aur Delete.
- **Cart & checkout** — "Select Delivery Address — Prices for Home",
  "Your Order — N items · ₹total", restaurant line + Clear cart, items
  with quantity steppers, "Add cooking request", "Apply coupon", Bill
  Details with Refresh bill, bottom bar "PAY USING UPI" / "Pay Now".
  Saaf bill breakdown (BHIMNEW ₹49.99 off min ₹99, PAYTMUPI ₹50 cashback
  min ₹100, Refer Cash ₹50 min ₹100, GST 5%). Checkout sheet me 3 steps
  (Address → Payment → Confirm), UPI/COD choice. Payment sirf Toing ke
  official UPI QR/link se hota hai — koi nakli QR ya fake success nahi.
- **Orders** — do tabs: "This Account" aur "Last 1 Hour" (count badge;
  yahan se place kiye gaye orders 60 minutes tak dikhte hain). Khaali hone
  par "No Orders Found" + Refresh. Account active ho to login nahi manga
  jata. Order history pehle **Swiggy Official (Builders Club MCP)**
  se aati hai — `get_food_orders` tool; nahi ho to `/api/orders` aur
  phone browser ka Swiggy session try hote hain.
- **Swiggy Official (Builders Club)** — Accounts me "Swiggy Official"
  card: Swiggy ka official API (OAuth 2.1 + PKCE, `mcp.swiggy.com`).
  "Connect Swiggy" dabate hi Swiggy ki apni consent screen khulti hai —
  wahan phone + OTP se login karein, phir code copy karke app me paste
  karein. Token sirf is device pe save hota hai (~5 din valid). Yehi
  connection asli order history deta hai; order/payment tools is backend
  se blocked hain — checkout hamesha phone browser se hota hai.
- **OTP SMS tip** — Swiggy ke SMS me 6-digit OTP ke saath ek 11-letter
  code bhi hota hai (jaise `GJM5duJTl6j`) — woh OTP **nahi** hai, woh SMS
  auto-read code hai. Sirf 6-digit number daalein.
- **Bulk** — "Bulk Claim" (refer ₹50 free cash, ₹50 per account;
  claimable count asli account state se) aur "Bulk Order" (10 max at
  once; fresh-account count). Dono ke wizards selection UI dete hain;
  claim/payment ki limitation neeche saaf likhi hai — koi fake claim ya
  fake order nahi hota. Neeche Settings bhi hain: stats, coupons, dark
  mode, backend URL set/test, proxy, BotFather steps, data export.
- **Polish** — purple theme (light white/purple, dark navy), sticky
  bottom nav with cart badge (Accounts, Address, Search, Cart, Orders,
  Bulk), Telegram haptic feedback (jahan available ho), lazy-loaded
  images, smooth sheet animations.

## Deploy (Vercel)

1. Is repo ko GitHub pe push karein, phir Vercel me **Import Project** karein.
2. Framework: kuch select karne ki zaroorat nahi — root me `index.html`
   static hai aur `api/*.py` Python serverless functions hain (`vercel.json`
   me `maxDuration: 30` set hai).
3. **Deploy** dabayein. Deploy ke baad URL milega, jaise
   `https://toing-orderbot.vercel.app`.
4. (Optional) Proxy chahiye to Vercel → Settings → Environment Variables me
   `TOING_PROXY` (single) ya `TOING_PROXIES` (comma-separated pool) set
   karein aur redeploy karein. Bina proxy ke bhi app direct chalti hai.
   Detail ke liye `PROXY.md` dekhein.
5. App kholne ke baad **Bulk → Backend (Vercel)** me wahi URL set karke
   **Test connection** dabayein — restaurants milne par backend live hai.

## Telegram bot se attach karein (BotFather)

1. Telegram me `@BotFather` kholein → `/mybots` → apna bot select karein.
2. **Bot Settings → Menu Button → Edit menu button URL** me is mini app ka
   link (Vercel URL ya jahan host kiya ho) paste karke save karein.
3. Bot chat me neeche Menu button aayega — wahi se mini app seedha khulega.

## Test karein

- **Backend:** Bulk tab → Backend URL → Test connection. `✅ Backend chal
  raha hai — N restaurants mile.` aana chahiye.
- **Proxy:** Bulk tab → Proxy → Status dekhein (sirf host dikhta hai,
  password kabhi nahi).
- **Login:** Accounts tab → mobile number → OTP (asli Toing server se aata
  hai) ya login JSON paste karein.
- **Order flow:** Search pe location select karein → restaurant/dish search
  karein → cart me add karein → address + receiver details bharein →
  Pay Now → checkout prepare → Confirm.

## Real endpoints (verified live 2026-11-28)

| Kaam | Endpoint | Evidence |
|---|---|---|
| Toing OTP send | `GET profile.swiggy.com/api/v3/app/sms_otp?mobile=` (Toing app headers) | OTP send ok (2 baar); 3rd baar Toing rate limit |
| Toing OTP verify | `POST profile.swiggy.com/api/v3/app/login/verify?otp_source=Sms-automatic` | OTP verify ok, registered true |
| Toing signup | `POST profile.swiggy.com/api/v3/app/signup` | Naye account ke liye use hota hai |
| Restaurants | `GET swiggy.com/dapi/restaurants/list/v5` | Live: 29 restaurants (Jaipur) |
| Search | `GET swiggy.com/dapi/restaurants/search/v3` | Live: 102 dishes (biryani) |
| Suggest | `GET swiggy.com/dapi/restaurants/search/suggest` | Live, working |
| Menu | `GET swiggy.com/dapi/menu/pl` (browser) / `menu_search` fallback | WAF 202 server-side; browser fallback working |
| Order history (web) | `GET swiggy.com/dapi/order/all` | **Session expired** — Toing login Swiggy web session nahi hai (2 real logins se verified) |
| Order history (official) | `POST mcp.swiggy.com/food` — `get_food_orders` (OAuth 2.1 + PKCE) | OAuth metadata 200, DCR 201, unauthenticated call 401 — user ko Swiggy consent screen pe login karke connect karna hota hai |
| Toing profile orders | `profile.swiggy.com/api/v3/app/orders` etc. | **Nahi hai** — 10 candidate paths live probe kiye, sab 404 |
| Swiggy web OTP | `dapi/auth/sms-otp` + `otp-verify` (csrfToken + `__SW` cookie) | Real aur documented, par server-side AWS WAF 202 challenge — sirf real browser me chalega |

## Honest limits

- **Orders history:** Toing login `profile.swiggy.com` se OTP verify hota
  hai — login sahi hai aur kaam karta hai. Par Swiggy ki order-history
  API (`/dapi/order/all`) ko Swiggy website ka session chahiye, jo Toing
  login se server ko nahi milta, isliye woh "session expired" bolti hai.
  Toing ka order-history ke liye koi apna endpoint bhi nahi hai — 10
  candidate paths live probe kiye, sab 404 mile. Dobara OTP login karne
  se ye theek nahi hoga — wahi Toing session phir milega. **Asli fix:**
  Accounts → **Swiggy Official** se Connect karein — Swiggy ke official
  Builders Club API (`get_food_orders`) se real history aati hai. Uske
  bina app phone browser ka apna Swiggy session try karti hai, phir
  limitation saaf batati hai. Is app se place kiye gaye orders
  "Last 1 Hour" tab aur Payment Pending me dikhte hain.
- **Swiggy Official connect:** iske liye user ko khud Swiggy ki consent
  screen pe phone + OTP se login karna hota hai (browser me). Token
  ~5 din valid rehta hai, refresh token v1 me nahi milta — expire hone
  par dobara Connect karna hota hai. MCP se order placement/payment
  nahi hota — checkout hamesha phone browser se hota hai.
- **Bulk Claim:** refer cash claim karne ka koi backend endpoint nahi hai,
  isliye Bulk Claim sirf selection UI hai — claim wahan se complete nahi
  hota aur koi fake success nahi dikhaya jata. Refer Cash ₹50 har account
  ke pehle ₹100+ order ke checkout me lagta hai.
- **Bulk Order:** 4-step wizard har selected account ke liye
  `/api/checkout_prepare` se asli bill prepare karta hai, par bulk payment
  is app me supported nahi hai — Pay step pe ruk jata hai, koi order place
  nahi hota aur koi paisa nahi kat-ta. Har account ko alag se real browser
  checkout karna hota hai.
- Swiggy ka `/dapi/menu/pl` endpoint server-side AWS WAF JavaScript
  challenge ke peeche hai — isliye menu pehle phone ke browser context se
  warm-up karke try hota hai, aur nahi mile to `/api/menu_search` se usi
  restaurant ke asli dish-search results dikhaye jate hain. Kabhi doosre
  restaurant ke dishes nahi dikhaye jate.
- Final checkout phone ke browser/WebView me hota hai — wahi WAF challenge
  pass hota hai. Agar Toing checkout block kare to app saaf bata deti hai,
  koi paisa nahi kat-ta aur cart safe rehta hai.
- Delivery fee aur final discount Toing checkout pe confirm hote hain —
  app apni taraf se fee invent nahi karti.
- Accounts, addresses, cart, favourites aur recent searches sirf aapke
  device/browser (localStorage) me save hote hain. Store banner ka koi
  store-bot link is build me set nahi hai.
