const API = 'http://127.0.0.1:8000'
const USER_ID = 'demo-user'
const app = document.getElementById('app')

async function fetchJson(path, opts = {}) {
  const res = await fetch(`${API}${path}`, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
    body: opts.body ? JSON.stringify(opts.body) : undefined
  })
  if (res.status === 204) return null
  return res.json()
}

async function renderCatalog() {
  const products = await fetchJson('/products')
  app.innerHTML = `<h2>CatalogPage</h2>${products.map(p => `<div class="card"><b>${p.name}</b><p>${p.description}</p><p>$${p.price.toFixed(2)}</p><button data-id="${p.id}">Add to Cart</button></div>`).join('')}`
  app.querySelectorAll('button[data-id]').forEach(btn => {
    btn.onclick = async () => {
      await fetchJson('/cart/items', { method: 'POST', body: { user_id: USER_ID, product_id: Number(btn.dataset.id), quantity: 1 } })
      alert('Added to cart')
    }
  })
}

async function renderCart() {
  const items = await fetchJson(`/cart/${USER_ID}`)
  app.innerHTML = `<h2>CartPage</h2>${items.map(i => `<div class="card"><b>${i.product.name}</b><p>Qty: ${i.quantity}</p><button data-add="${i.id}">+1</button><button data-del="${i.id}">Remove</button></div>`).join('')}<button id="checkout" ${items.length ? '' : 'disabled'}>Checkout</button><p id="msg"></p>`
  app.querySelectorAll('button[data-add]').forEach(btn => btn.onclick = async () => {
    const id = Number(btn.dataset.add)
    const current = items.find(i => i.id === id)
    await fetchJson(`/cart/items/${id}`, { method: 'PATCH', body: { quantity: (current?.quantity || 1) + 1 } })
    renderCart()
  })
  app.querySelectorAll('button[data-del]').forEach(btn => btn.onclick = async () => { await fetchJson(`/cart/items/${btn.dataset.del}`, { method: 'DELETE' }); renderCart() })
  document.getElementById('checkout').onclick = async () => {
    const order = await fetchJson('/orders', { method: 'POST', body: { user_id: USER_ID } })
    document.getElementById('msg').textContent = `Order #${order.id} created for $${order.total}`
    renderCart()
  }
}

function renderChat() {
  app.innerHTML = `<h2>ChatPage</h2><form id="chatf"><input id="msg" placeholder="style/search/add/checkout" /><button>Send</button></form><div id="chatlog"></div>`
  const form = document.getElementById('chatf')
  form.onsubmit = async (e) => {
    e.preventDefault()
    const msg = document.getElementById('msg').value
    const res = await fetchJson('/chat', { method: 'POST', body: { user_id: USER_ID, message: msg } })
    const log = document.getElementById('chatlog')
    log.innerHTML += `<p><b>you:</b> ${msg}</p><p><b>ai:</b> ${res.reply}</p>`
    form.reset()
  }
}

function renderOrderSummary() {
  app.innerHTML = `<h2>OrderSummaryPage</h2><p>Checkout from Cart or Chat to place orders.</p>`
}

async function router() {
  const hash = location.hash.replace('#', '') || 'catalog'
  if (hash === 'catalog') return renderCatalog()
  if (hash === 'cart') return renderCart()
  if (hash === 'chat') return renderChat()
  return renderOrderSummary()
}

window.addEventListener('hashchange', router)
router()
