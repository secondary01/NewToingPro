# CHANGELOG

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
