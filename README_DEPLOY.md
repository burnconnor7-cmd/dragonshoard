# The Dragon's Hoard — Live DND Store

This is a live DND shop with real-time stock and basket reservations.

When a player adds an item to their basket:

1. The server immediately removes 1 from that item’s live stock.
2. Every connected player sees the stock update instantly through Socket.IO.
3. If the item was unique and the stock reaches 0, it disappears from the shop while “Hide sold out items” is enabled.
4. If the player removes the item or clears their basket, the stock returns live for everyone.
5. If they confirm purchase, the item stays removed from the shop.

## Run locally

```bash
npm install
npm start
```

Open:

```text
http://localhost:3000
```

To test live updates, open the site in two browser windows. Add a unique item in one window and you will see it vanish or update in the other.

## Deploy to Render

1. Put this folder into a GitHub repository.
2. In Render, choose **New +** → **Web Service**.
3. Connect the GitHub repo.
4. Use these settings:
   - Runtime: **Node**
   - Build command: `npm install`
   - Start command: `npm start`
5. Deploy.

Render will give you a live URL. Share that URL with your players.

## Important note about saving stock

The app saves live stock to `data/catalog.json` and baskets to `data/carts.json` while the server is running.

For a proper long-running campaign, use one of these:

- Render persistent disk, or
- a database such as Supabase, Firebase, Upstash Redis, or PostgreSQL.

Without persistent storage, stock may reset after a redeploy or server restart.

## DM reset

There is a **DM Reset** button in the top bar.

Default reset code:

```text
dragon
```

To change it on Render, add an environment variable:

```text
DM_RESET_CODE=your-secret-code
```

## Basket expiry

Basket reservations expire after 30 minutes by default. To change it, add an environment variable:

```text
CART_TTL_MINUTES=60
```

## Edit items

Edit `data/catalog.json` to add, remove, rename or restock items. Each item has:

- `id`
- `name`
- `category`
- `rarity`
- `price`
- `stock`
- `baseStock`
- `image`
- `tags`
- `desc`

Categories used by the front end:

- `weapons`
- `armour`
- `potions`
- `rare`
- `common`
- `gear`
- `tavern`
