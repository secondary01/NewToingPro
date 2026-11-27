# Toing — Order Mini App

Telegram Mini App jisse aap Toing/Swiggy se real food order kar sakte hain —
real restaurants, real dishes, real OTP login aur real UPI/COD checkout.
Koi demo, sample ya fake data nahi hai: jo kuch dikhta hai, woh backend
(`/api/*`) se aaye asli data se dikhta hai.

## Features

- **Home** — location bar + greeting, prominent search, live offers carousel
  (sirf un restaurants ke `discountHeader`/`discountSubHeader` se jo API ne
  diye hain), category grid (Biryani, Pizza, Burger, North Indian, South
  Indian, Chinese, Desserts, Beverages, … — tap karte hi wahi search chalta
  hai), Top Rated / Fast Delivery / Pure Veg rails, favourites section aur
  poori restaurant list.
- **Restaurants** — badi real photo (Swiggy cloudinary `imageId`, `w_400`),
  rating badge, delivery time, distance, cost for two, discount ribbon,
  Open/Band aur Pure Veg badge. Loading me skeleton cards, khaali hone par
  empty state aur Retry button.
- **Search** — dishes/restaurants search, `/api/suggest` dropdown, recent
  searches (device pe, max 8), trending chips, cuisine chips, veg-only aur
  rating/fast/pure-veg filters, sorting.
- **Menu & dish detail** — sticky category chips, in-menu search, veg toggle,
  dishes category-wise grouped, price/rating sort (rating sirf jahan data
  me ho), dish pe tap karte hi bottom sheet: badi photo, description, veg
  badge, price, addons, quantity stepper aur Add to Cart.
- **Favourites** — restaurant aur dish pe ❤️, device pe save
  (`toing_favourites`), Home pe Favourites section aur Favourites-only filter.
- **Cart & checkout** — bachat progress (coupon + Refer Cash), delivery
  instructions note (sirf device pe, checkout summary me dikhta hai), saaf
  bill breakdown (BHIMNEW ₹49.99 off min ₹99, PAYTMUPI ₹50 cashback min
  ₹100, Refer Cash ₹50 min ₹100, GST 5%). Checkout sheet me 3 steps
  (Address → Payment → Confirm), UPI/COD choice. Payment sirf Toing ke
  official UPI QR/link se hota hai — koi nakli QR ya fake success nahi.
- **Orders** — asli order history (`/api/orders`), tracking timeline
  (Placed → Preparing → On the way → Delivered) jo sirf Toing ke real status
  string se chalta hai — Delivered tabhi dikhta hai jab status me delivered
  ho. Refresh aur Reorder buttons.
- **Accounts/Profile** — active account header, wallet/refer balance, stats,
  switch/logout, OTP login ya login-JSON se login, export.
- **Tools** — backend URL set/test, proxy status/add/remove, dark-mode toggle
  (`toing_theme`, system setting default), coupons.
- **Polish** — Swiggy-style spacing/typography, sticky bottom nav with cart
  badge, Telegram haptic feedback (jahan available ho), lazy-loaded images,
  smooth sheet animations.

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
5. App kholne ke baad **Tools → Backend (Vercel)** me wahi URL set karke
   **Test connection** dabayein — restaurants milne par backend live hai.

## Telegram bot se attach karein (BotFather)

1. Telegram me `@BotFather` kholein → `/mybots` → apna bot select karein.
2. **Bot Settings → Menu Button → Edit menu button URL** me is mini app ka
   link (Vercel URL ya jahan host kiya ho) paste karke save karein.
3. Bot chat me neeche Menu button aayega — wahi se mini app seedha khulega.

## Test karein

- **Backend:** Tools tab → Backend URL → Test connection. `✅ Backend chal
  raha hai — N restaurants mile.` aana chahiye.
- **Proxy:** Tools tab → Proxy → Status dekhein (sirf host dikhta hai,
  password kabhi nahi).
- **Login:** Accounts tab → mobile number → OTP (asli Toing server se aata
  hai) ya login JSON paste karein.
- **Order flow:** Location set karein → restaurant/dish search karein →
  cart me add karein → address + receiver details bharein → Pay Now →
  checkout prepare → Confirm.

## Honest limits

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
  device/browser (localStorage) me save hote hain.
