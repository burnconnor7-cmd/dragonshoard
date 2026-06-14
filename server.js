const fs = require('fs');
const path = require('path');
const express = require('express');
const http = require('http');
const { Server } = require('socket.io');

const app = express();
const server = http.createServer(app);
const io = new Server(server, {
  cors: { origin: '*', methods: ['GET', 'POST'] },
  pingInterval: 10000,
  pingTimeout: 20000
});

const PORT = process.env.PORT || 3000;
const DATA_DIR = path.join(__dirname, 'data');
const CATALOG_PATH = path.join(DATA_DIR, 'catalog.json');
const CARTS_PATH = path.join(DATA_DIR, 'carts.json');
const CART_TTL_MS = Number(process.env.CART_TTL_MINUTES || 30) * 60 * 1000;

function readJson(filePath, fallback) {
  try {
    if (!fs.existsSync(filePath)) return fallback;
    return JSON.parse(fs.readFileSync(filePath, 'utf8'));
  } catch (error) {
    console.error(`Could not read ${filePath}:`, error);
    return fallback;
  }
}

function writeJson(filePath, data) {
  try {
    fs.mkdirSync(path.dirname(filePath), { recursive: true });
    fs.writeFileSync(filePath, JSON.stringify(data, null, 2));
  } catch (error) {
    console.error(`Could not write ${filePath}:`, error);
  }
}

let catalog = readJson(CATALOG_PATH, []);
catalog = catalog.map((item) => ({
  ...item,
  baseStock: Number.isFinite(item.baseStock) ? item.baseStock : item.stock,
  stock: Math.max(0, Number.isFinite(item.stock) ? item.stock : 0)
}));
writeJson(CATALOG_PATH, catalog);

let carts = readJson(CARTS_PATH, {});

function getItem(itemId) {
  return catalog.find((item) => item.id === itemId);
}

function cleanCart(playerId) {
  const cart = carts[playerId] || { items: {}, updatedAt: Date.now() };
  cart.items = cart.items || {};
  for (const [id, qty] of Object.entries(cart.items)) {
    if (!getItem(id) || qty <= 0) delete cart.items[id];
  }
  carts[playerId] = cart;
  return cart;
}

function cartPayload(playerId) {
  const cart = cleanCart(playerId);
  const items = Object.entries(cart.items)
    .map(([id, qty]) => {
      const item = getItem(id);
      if (!item) return null;
      return { ...item, qty, lineTotal: qty * item.price };
    })
    .filter(Boolean);

  return {
    items,
    count: items.reduce((sum, item) => sum + item.qty, 0),
    total: items.reduce((sum, item) => sum + item.lineTotal, 0),
    updatedAt: cart.updatedAt || Date.now(),
    expiresAt: (cart.updatedAt || Date.now()) + CART_TTL_MS
  };
}

function stockPayload() {
  return catalog.map((item) => ({ id: item.id, stock: item.stock }));
}

function saveState() {
  writeJson(CATALOG_PATH, catalog);
  writeJson(CARTS_PATH, carts);
}

function emitStockUpdate(reason, by, itemId) {
  io.emit('stock:update', { items: stockPayload(), reason, by, itemId, at: Date.now() });
}

function emitCart(playerId) {
  io.to(`player:${playerId}`).emit('cart:update', cartPayload(playerId));
}

function reserveItem(playerId, itemId) {
  const item = getItem(itemId);
  if (!item) return { ok: false, message: 'That item no longer exists.' };
  if (item.stock <= 0) return { ok: false, message: `${item.name} has already been taken.` };

  const cart = cleanCart(playerId);
  item.stock -= 1;
  cart.items[itemId] = (cart.items[itemId] || 0) + 1;
  cart.updatedAt = Date.now();
  saveState();

  emitCart(playerId);
  emitStockUpdate('reserved', playerId, itemId);
  return { ok: true, message: `${item.name} added to basket.` };
}

function releaseItem(playerId, itemId) {
  const item = getItem(itemId);
  const cart = cleanCart(playerId);
  if (!item || !cart.items[itemId]) return { ok: false, message: 'That item is not in your basket.' };

  cart.items[itemId] -= 1;
  if (cart.items[itemId] <= 0) delete cart.items[itemId];
  item.stock += 1;
  cart.updatedAt = Date.now();
  saveState();

  emitCart(playerId);
  emitStockUpdate('released', playerId, itemId);
  return { ok: true, message: `${item.name} returned to stock.` };
}

function clearCart(playerId) {
  const cart = cleanCart(playerId);
  const entries = Object.entries(cart.items);
  if (!entries.length) return { ok: true, message: 'Basket is already empty.' };

  for (const [id, qty] of entries) {
    const item = getItem(id);
    if (item) item.stock += qty;
  }
  cart.items = {};
  cart.updatedAt = Date.now();
  saveState();

  emitCart(playerId);
  emitStockUpdate('basket-cleared', playerId, null);
  return { ok: true, message: 'Basket cleared and stock returned.' };
}

function checkoutCart(playerId) {
  const cart = cleanCart(playerId);
  if (!Object.keys(cart.items).length) return { ok: false, message: 'Your basket is empty.' };

  cart.items = {};
  cart.updatedAt = Date.now();
  saveState();
  emitCart(playerId);
  emitStockUpdate('checkout', playerId, null);
  return { ok: true, message: 'Purchase confirmed. Reserved stock has been removed from the shop.' };
}

function expireOldCarts() {
  const now = Date.now();
  let changed = false;

  for (const [playerId, cart] of Object.entries(carts)) {
    if (!cart || !cart.items || !Object.keys(cart.items).length) continue;
    if (now - (cart.updatedAt || now) < CART_TTL_MS) continue;

    for (const [id, qty] of Object.entries(cart.items)) {
      const item = getItem(id);
      if (item) item.stock += qty;
    }
    cart.items = {};
    cart.updatedAt = now;
    changed = true;
    emitCart(playerId);
  }

  if (changed) {
    saveState();
    emitStockUpdate('expired-basket', 'system', null);
  }
}
setInterval(expireOldCarts, 60 * 1000);

app.use(express.static(path.join(__dirname, 'public')));
app.get('/api/catalog', (_req, res) => res.json(catalog));
app.get('/api/health', (_req, res) => res.json({ ok: true, items: catalog.length }));

io.on('connection', (socket) => {
  const playerId = String(socket.handshake.auth?.playerId || socket.id).slice(0, 80);
  socket.join(`player:${playerId}`);
  cleanCart(playerId);

  socket.emit('shop:init', {
    catalog,
    cart: cartPayload(playerId),
    cartTtlMinutes: Math.round(CART_TTL_MS / 60000)
  });

  socket.on('cart:add', (itemId, reply) => {
    const result = reserveItem(playerId, itemId);
    if (typeof reply === 'function') reply(result);
  });

  socket.on('cart:remove', (itemId, reply) => {
    const result = releaseItem(playerId, itemId);
    if (typeof reply === 'function') reply(result);
  });

  socket.on('cart:clear', (reply) => {
    const result = clearCart(playerId);
    if (typeof reply === 'function') reply(result);
  });

  socket.on('cart:checkout', (reply) => {
    const result = checkoutCart(playerId);
    if (typeof reply === 'function') reply(result);
  });

  socket.on('dm:reset-stock', (code, reply) => {
    if (code !== process.env.DM_RESET_CODE && code !== 'dragon') {
      if (typeof reply === 'function') reply({ ok: false, message: 'Wrong DM reset code.' });
      return;
    }
    catalog = catalog.map((item) => ({ ...item, stock: item.baseStock }));
    carts = {};
    saveState();
    io.emit('shop:init', { catalog, cart: { items: [], count: 0, total: 0 }, cartTtlMinutes: Math.round(CART_TTL_MS / 60000) });
    emitStockUpdate('dm-reset', 'dm', null);
    if (typeof reply === 'function') reply({ ok: true, message: 'Stock reset to starting values.' });
  });
});

server.listen(PORT, () => {
  console.log(`Live DND shop running on http://localhost:${PORT}`);
});
