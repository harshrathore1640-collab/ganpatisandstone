const find = selector => document.querySelector(selector)
const menu = find('.menu')
function setMenu(open) {
  find('nav').classList.toggle('open', open)
  menu.setAttribute('aria-expanded', String(open))
  menu.textContent = open ? '×' : '☰'
}
menu.onclick = () => setMenu(!find('nav').classList.contains('open'))
find('nav').onclick = () => setMenu(false)
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') setMenu(false)
})
const slides = [['hero','Jodhpur Sandstone'],['home','Residential Elevations'],['gate','Stone Gateways']]
let current = 0
document.querySelectorAll('aside button').forEach((button, index) => {
  button.onclick = () => {
    current = (current + (index ? 1 : -1) + slides.length) % slides.length
    const [image, caption] = slides[current]
    find('.hero img').src = '/assets/' + image + '.webp'
    find('.hero img').alt = caption
    find('aside strong').textContent = caption
    find('aside span').textContent = '0' + (current + 1)
  }
})
document.querySelectorAll('.filters button').forEach(button => {
  button.onclick = () => {
    document.querySelectorAll('.filters button').forEach(item => item.setAttribute('aria-pressed', String(item === button)))
    document.querySelectorAll('[data-group]').forEach(item => {
      item.hidden = button.textContent !== 'All' && item.dataset.group !== button.textContent
    })
  }
})

const dialog = find('dialog')
const viewport = find('.viewport')
const catalog = fetch('/assets/catalog.json').then(response => response.json())
let position = 0
function reference(index) {
  return 'GS-' + String(index + 1).padStart(2, '0')
}
async function display(index) {
  const items = await catalog
  position = (index + items.length) % items.length
  const [key, title, caption] = items[position]
  viewport.classList.remove('zoom')
  find('#zoom').textContent = 'Zoom'
  find('.viewport img').src = '/assets/' + key + '.webp'
  find('.viewport img').alt = title
  find('dialog h3').textContent = reference(position) + ' · ' + title
  find('dialog p').textContent = caption
  find('dialog a').href = '/enquiry/?design=' + key
  dialog.scrollTop = 0
}
document.querySelectorAll('[data-item]').forEach(button => {
  button.onclick = async () => {
    await display((await catalog).findIndex(item => item[0] === button.dataset.item))
    dialog.showModal()
  }
})
find('#prev').onclick = () => display(position - 1)
find('#next').onclick = () => display(position + 1)
find('#close').onclick = () => dialog.close()
find('#zoom').onclick = () => {
  find('#zoom').textContent = viewport.classList.toggle('zoom') ? 'Reset' : 'Zoom'
}
find('#full').onclick = () => dialog.classList.toggle('expanded')
dialog.onclose = () => dialog.classList.remove('expanded')
dialog.onkeydown = event => {
  if (event.key === 'ArrowRight') display(position + 1)
  if (event.key === 'ArrowLeft') display(position - 1)
}
let start = 0
viewport.ontouchstart = event => { start = event.touches[0].clientX }
viewport.ontouchend = event => {
  const shift = event.changedTouches[0].clientX - start
  if (Math.abs(shift) > 55 && !viewport.classList.contains('zoom')) display(position + (shift < 0 ? 1 : -1))
}
const form = find('form')
if (form) {
  catalog.then(items => {
    const id = new URLSearchParams(location.search).get('design')
    const index = items.findIndex(item => item[0] === id)
    if (index < 0) return
    form.elements.Reference.value = reference(index) + ' · ' + items[index][1]
    if (index < 5) form.elements.Stone.value = items[index][1]
    else form.elements.Work.value = items[index][1]
  })
  function message() {
    const fields = Array.from(new FormData(form)).filter(([,value]) => value.trim())
    return 'Hello Ganpati Sandstone, please quote for my project.\n' + fields.map(([key,value]) => key + ': ' + value.trim()).join('\n')
  }
  const phone = form.elements.Phone
  phone.oninput = () => {
    const count = phone.value.replace(/\D/g, '').length
    phone.setCustomValidity(count >= 10 && count <= 15 ? '' : 'Please enter 10 to 15 digits.')
  }
  form.onsubmit = event => {
    event.preventDefault()
    location.href = 'https://wa.me/917014470989?text=' + encodeURIComponent(message())
  }
  find('#copy').onclick = async () => {
    if (!form.reportValidity()) return
    try {
      await navigator.clipboard.writeText(message())
      find('output').textContent = 'Enquiry copied.'
    } catch {
      find('output').textContent = message()
    }
  }
}
if (find('#reviews')) {
  fetch('/assets/reviews.json').then(response => response.json()).then(({profile, reviews}) => {
    if (!profile || !reviews.length) return
    const card = document.createElement('article')
    const google = find('#reviews a')
    google.href = profile
    google.textContent = 'Read Reviews on Google ↗'
    const next = document.createElement('button')
    next.textContent = 'Next review →'
    let cursor = 0
    function advance() {
      const review = reviews[cursor]
      card.textContent = review.text + ' — ' + review.author + ' · ' + review.rating + '/5 · ' + review.date
      cursor = (cursor + 1) % reviews.length
    }
    next.onclick = advance
    advance()
    next.hidden = reviews.length === 1
    find('#reviews').replaceChildren(card, next, google)
  })
}
