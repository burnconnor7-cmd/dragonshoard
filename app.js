const categories = [
  {
    id: 'weapons',
    nav: 'Armoury',
    title: 'Armoury of Blades',
    description: 'Real steel for fighters, rogues, rangers and anyone who solves problems with sharp edges.',
    hero: '/images/hero-weapons.png'
  },
  {
    id: 'armour',
    nav: 'Armour',
    title: 'The Iron Ward',
    description: 'Plate, leather, shields and helms for players who plan on surviving the next room.',
    hero: '/images/hero-armour.png'
  },
  {
    id: 'potions',
    nav: 'Potions',
    title: 'The Alchemist Shelf',
    description: 'Glowing draughts, strange flasks and emergency healing for when the dice betray you.',
    hero: '/images/hero-potions.png'
  },
  {
    id: 'rare',
    nav: 'Rare Items',
    title: 'Relic Vault',
    description: 'One-of-a-kind magic items. When a player takes one, it disappears from the live shop.',
    hero: '/images/hero-rare.png'
  },
  {
    id: 'common',
    nav: 'Common Items',
    title: 'Common Goods',
    description: 'Torches, rope, rations and the boring items that somehow save the whole party.',
    hero: '/images/hero-common.png'
  },
  {
    id: 'gear',
    nav: 'Adventuring Gear',
    title: 'Adventuring Gear',
    description: 'Useful kit for climbing, camping, exploring, sneaking and surviving bad decisions.',
    hero: '/images/hero-gear.png'
  },
  {
    id: 'tavern',
    nav: 'Food & Tavern',
    title: 'Tavern Stores',
    description: 'Food, drink and comfort items for the road between battles.',
    hero: '/images/hero-tavern.png'
  }
];

const rarityColors = {
  Common: '#d6c297',
  Uncommon: '#4dd487',
  Rare: '#7796ff',
  'Very Rare': '#c17bff',
  Legendary: '#ffbe3f'
};

const state = {
  playerId: getPlayerId(),
  catalog: [],
  cart: { items: [], count: 0, total: 0 },
  category: 'weapons',
  rarity: 'all',
  tag: 'all',
  query: '',
  maxPrice: 1300,
  hideEmpty: true,
  ready: false
};

const els = {
  nav: document.getElementById('categoryNav'),
  products: document.getElementById('products'),
  categoryHero: document.getElementById('categoryHero'),
  categoryTitle: document.getElementById('categoryTitle'),
  categoryDescription: document.getElementById('categoryDescription'),
  globalSearch: document.getElementById('globalSearch'),
  rarityFilter: document.getElementById('rarityFilter'),
  tagFilter: document.getElementById('tagFilter'),
  maxPrice: document.getElementById('maxPrice'),
  maxPriceLabel: document.getElementById('maxPriceLabel'),
  hideEmpty: document.getElementById('hideEmpty'),
  resultCount: document.getElementById('resultCount'),
  basketDrawer: document.getElementById('basketDrawer'),
  drawerBackdrop: document.getElementById('drawerBackdrop'),
  openBasket: document.getElementById('openBasket'),
  closeBasket: document.getElementById('closeBasket'),
  basketItems: document.getElementById('basketItems'),
  basketTotal: document.getElementById('basketTotal'),
  basketTotalTop: document.getElementById('basketTotalTop'),
  checkoutButton: document.getElementById('checkoutButton'),
  clearButton: document.getElementById('clearButton'),
  toastWrap: document.getElementById('toastWrap'),
  dmButton: document.getElementById('dmButton')
};

const socket = io({ auth: { playerId: state.playerId } });

initUI();
bindEvents();

socket.on('connect', () => {
  toast('Connected to the live shop.');
});

socket.on('disconnect', () => {
  toast('Connection lost. Reconnecting...', true);
});

socket.on('connect_error', () => {
  toast('Could not connect to the live stock server.', true);
});

socket.on('shop:init', (payload) => {
  state.catalog = payload.catalog || [];
  if (payload.cart) state.cart = payload.cart;
  state.ready = true;
  renderAll();
});

socket.on('stock:update', (payload) => {
  const before = new Map(state.catalog.map((item) => [item.id, item.stock]));
  for (const change of payload.items || []) {
    const item = state.catalog.find((entry) => entry.id === change.id);
    if (item) item.stock = change.stock;
  }

  renderProducts();
  renderBasket();

  if (payload.by && payload.by !== state.playerId && payload.reason === 'reserved') {
    const item = state.catalog.find((entry) => entry.id === payload.itemId);
    if (item && before.get(item.id) !== item.stock) toast(`Another player reserved ${item.name}. Stock updated live.`);
  }
  if (payload.reason === 'expired-basket') toast('An old basket expired. Some items returned to stock.');
});

socket.on('cart:update', (cart) => {
  state.cart = cart || { items: [], count: 0, total: 0 };
  renderBasket();
});

function getPlayerId() {
  const key = 'dragon-hoard-player-id';
  let value = localStorage.getItem(key);
  if (!value) {
    value = crypto.randomUUID ? crypto.randomUUID() : `player-${Date.now()}-${Math.random().toString(16).slice(2)}`;
    localStorage.setItem(key, value);
  }
  return value;
}

function initUI() {
  els.nav.innerHTML = categories.map((cat) => `<button type="button" data-category="${cat.id}">${cat.nav}</button>`).join('');
  setCategory(state.category);
}

function bindEvents() {
  els.nav.addEventListener('click', (event) => {
    const button = event.target.closest('button[data-category]');
    if (!button) return;
    setCategory(button.dataset.category);
    renderAll();
  });

  els.globalSearch.addEventListener('input', () => {
    state.query = els.globalSearch.value.trim().toLowerCase();
    renderProducts();
  });

  els.rarityFilter.addEventListener('change', () => {
    state.rarity = els.rarityFilter.value;
    renderProducts();
  });

  els.tagFilter.addEventListener('change', () => {
    state.tag = els.tagFilter.value;
    renderProducts();
  });

  els.maxPrice.addEventListener('input', () => {
    state.maxPrice = Number(els.maxPrice.value);
    updatePriceLabel();
    renderProducts();
  });

  els.hideEmpty.addEventListener('change', () => {
    state.hideEmpty = els.hideEmpty.checked;
    renderProducts();
  });

  els.products.addEventListener('click', (event) => {
    const button = event.target.closest('[data-add]');
    if (!button || button.disabled) return;
    addItem(button.dataset.add);
  });

  els.basketItems.addEventListener('click', (event) => {
    const addButton = event.target.closest('[data-basket-add]');
    const removeButton = event.target.closest('[data-basket-remove]');
    if (addButton) addItem(addButton.dataset.basketAdd);
    if (removeButton) removeItem(removeButton.dataset.basketRemove);
  });

  els.openBasket.addEventListener('click', openBasket);
  els.closeBasket.addEventListener('click', closeBasket);
  els.drawerBackdrop.addEventListener('click', closeBasket);

  els.checkoutButton.addEventListener('click', () => {
    if (!state.cart.count) {
      toast('Your basket is empty.', true);
      return;
    }
    socket.emit('cart:checkout', (response) => {
      toast(response.message, !response.ok);
      if (response.ok) closeBasket();
    });
  });

  els.clearButton.addEventListener('click', () => {
    socket.emit('cart:clear', (response) => toast(response.message, !response.ok));
  });

  els.dmButton.addEventListener('click', () => {
    const code = prompt('DM reset code:');
    if (!code) return;
    socket.emit('dm:reset-stock', code.trim(), (response) => toast(response.message, !response.ok));
  });
}

function setCategory(categoryId) {
  const category = categories.find((entry) => entry.id === categoryId) || categories[0];
  state.category = category.id;
  document.body.className = `theme-${category.id}`;
  els.categoryHero.style.setProperty('--hero-image', `url('${category.hero}')`);
  els.categoryTitle.textContent = category.title;
  els.categoryDescription.textContent = category.description;
  [...els.nav.querySelectorAll('button')].forEach((button) => {
    button.classList.toggle('active', button.dataset.category === category.id);
  });
  rebuildTagFilter();
}

function renderAll() {
  rebuildTagFilter();
  updatePriceLabel();
  renderProducts();
  renderBasket();
}

function rebuildTagFilter() {
  const current = state.tag;
  const tags = new Set();
  state.catalog
    .filter((item) => item.category === state.category)
    .forEach((item) => (item.tags || []).forEach((tag) => tags.add(tag)));

  els.tagFilter.innerHTML = '<option value="all">All types</option>' + [...tags]
    .sort()
    .map((tag) => `<option value="${escapeAttr(tag)}">${toTitle(tag)}</option>`)
    .join('');

  if ([...tags].includes(current)) {
    els.tagFilter.value = current;
  } else {
    state.tag = 'all';
    els.tagFilter.value = 'all';
  }
}

function renderProducts() {
  if (!state.ready) {
    els.products.innerHTML = '<div class="empty-basket">Loading the shop...</div>';
    return;
  }

  const items = state.catalog
    .filter((item) => item.category === state.category)
    .filter((item) => state.rarity === 'all' || item.rarity === state.rarity)
    .filter((item) => state.tag === 'all' || (item.tags || []).includes(state.tag))
    .filter((item) => item.price <= state.maxPrice)
    .filter((item) => !state.hideEmpty || item.stock > 0)
    .filter(matchesQuery)
    .sort((a, b) => {
      if (a.stock > 0 && b.stock <= 0) return -1;
      if (a.stock <= 0 && b.stock > 0) return 1;
      return a.price - b.price;
    });

  els.resultCount.textContent = String(items.length);
  els.products.innerHTML = items.length
    ? items.map(productCard).join('')
    : `<div class="empty-state">
        <h3>No goods match those filters.</h3>
        <p>Try another rarity, raise the max price, or show sold out items.</p>
      </div>`;
}

function productCard(item) {
  const stockText = item.stock > 0 ? `${item.stock} in stock` : 'Taken by players';
  const stockClass = item.stock <= 1 ? 'stock low' : 'stock';
  const disabled = item.stock <= 0 ? 'disabled' : '';
  const buttonText = item.stock <= 0 ? 'Already Taken' : 'Add to Basket';
  const rarityColor = rarityColors[item.rarity] || '#e6d9ba';

  return `
    <article class="product-card ${item.stock <= 0 ? 'out' : ''}" style="--rarity-color:${rarityColor}">
      <div class="product-image-wrap">
        <img src="${escapeAttr(item.image)}" alt="${escapeAttr(item.name)}" loading="lazy" />
        <span class="rarity-badge">${escapeHtml(item.rarity)}</span>
      </div>
      <div class="card-body">
        <h3>${escapeHtml(item.name)}</h3>
        <p>${escapeHtml(item.desc)}</p>
        <div class="tags">${(item.tags || []).map((tag) => `<span class="tag">${escapeHtml(toTitle(tag))}</span>`).join('')}</div>
        <div class="card-meta">
          <span class="price">${formatGp(item.price)}</span>
          <span class="${stockClass}">${stockText}</span>
        </div>
        <button class="add-button" type="button" data-add="${escapeAttr(item.id)}" ${disabled}>${buttonText}</button>
      </div>
    </article>`;
}

function renderBasket() {
  const cart = state.cart || { items: [], count: 0, total: 0 };
  els.basketTotal.textContent = formatGp(cart.total || 0);
  els.basketTotalTop.textContent = formatGp(cart.total || 0);
  els.openBasket.setAttribute('aria-label', `Open basket with ${cart.count || 0} items`);

  if (!cart.items || !cart.items.length) {
    els.basketItems.innerHTML = '<p class="empty-basket">Your basket is empty. Add an item to reserve it from the live shop.</p>';
    return;
  }

  els.basketItems.innerHTML = cart.items.map((item) => {
    const liveItem = state.catalog.find((entry) => entry.id === item.id) || item;
    const canAddMore = liveItem.stock > 0;
    return `
      <div class="basket-line">
        <img src="${escapeAttr(item.image)}" alt="${escapeAttr(item.name)}" />
        <div>
          <h3>${escapeHtml(item.name)}</h3>
          <p>${escapeHtml(item.rarity)} · ${formatGp(item.price)} each</p>
          <div class="qty-controls">
            <button type="button" data-basket-remove="${escapeAttr(item.id)}" aria-label="Remove one ${escapeAttr(item.name)}">−</button>
            <span>Qty ${item.qty}</span>
            <button type="button" data-basket-add="${escapeAttr(item.id)}" ${canAddMore ? '' : 'disabled'} aria-label="Add one more ${escapeAttr(item.name)}">+</button>
          </div>
        </div>
        <div class="line-total">${formatGp(item.lineTotal)}</div>
      </div>`;
  }).join('');
}

function matchesQuery(item) {
  if (!state.query) return true;
  const haystack = [item.name, item.desc, item.rarity, item.category, ...(item.tags || [])].join(' ').toLowerCase();
  return haystack.includes(state.query);
}

function addItem(itemId) {
  socket.emit('cart:add', itemId, (response) => {
    toast(response.message, !response.ok);
    if (response.ok) openBasket();
  });
}

function removeItem(itemId) {
  socket.emit('cart:remove', itemId, (response) => toast(response.message, !response.ok));
}

function openBasket() {
  els.basketDrawer.classList.add('open');
  els.drawerBackdrop.classList.add('open');
}

function closeBasket() {
  els.basketDrawer.classList.remove('open');
  els.drawerBackdrop.classList.remove('open');
}

function toast(message, isError = false) {
  const node = document.createElement('div');
  node.className = `toast ${isError ? 'error' : ''}`;
  node.textContent = message;
  els.toastWrap.appendChild(node);
  setTimeout(() => node.remove(), 4200);
}

function updatePriceLabel() {
  els.maxPriceLabel.textContent = state.maxPrice >= Number(els.maxPrice.max) ? 'Any' : formatGp(state.maxPrice);
}

function formatGp(value) {
  return `${Number(value || 0).toLocaleString('en-GB')} gp`;
}

function toTitle(value) {
  return String(value).replace(/-/g, ' ').replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function escapeHtml(value) {
  return String(value)
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function escapeAttr(value) {
  return escapeHtml(value);
}
