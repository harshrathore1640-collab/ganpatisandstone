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
const hero = find('.hero')
if (hero) {
  let current = 0
  let timer
  const pause = find('.pause')
  let paused = matchMedia('(prefers-reduced-motion: reduce)').matches
  function schedule() {
    clearTimeout(timer)
    pause.textContent = ''
    pause.classList.toggle('playing', !paused)
    pause.setAttribute('aria-label', paused ? 'Play slideshow' : 'Pause slideshow')
    if (!paused && !document.hidden) timer = setTimeout(() => advance(1), 6000)
  }
  function advance(step) {
    current = (current + step + slides.length) % slides.length
    const [image, caption] = slides[current]
    const photo = find('.hero img')
    photo.src = '/assets/' + image + '.webp'
    photo.alt = caption
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
      photo.animate([{opacity: .55}, {opacity: 1}], {duration: 500})
    }
    find('aside strong').textContent = caption
    find('aside span').textContent = '0' + (current + 1)
    schedule()
  }
  hero.querySelectorAll('aside button:not(.pause)').forEach((button, index) => {
    button.onclick = () => advance(index ? 1 : -1)
  })
  pause.onclick = () => {
    paused = !paused
    schedule()
  }
  document.addEventListener('visibilitychange', schedule)
  schedule()
}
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
let sequence = []
function reference(index) {
  return 'GS-' + String(index + 1).padStart(2, '0')
}
async function display(index) {
  const items = await catalog
  position = (index + sequence.length) % sequence.length
  const [key, title, caption] = items[sequence[position]]
  viewport.classList.remove('zoom')
  find('#zoom').textContent = 'Zoom'
  find('.viewport img').src = '/assets/' + (key === 'door' ? 'door-1' : key) + '.webp'
  find('.viewport img').alt = title
  find('dialog h3').textContent = reference(sequence[position]) + ' · ' + title
  find('dialog p').textContent = caption
  find('dialog a').href = '/enquiry/?design=' + key
  dialog.scrollTop = 0
}
document.querySelectorAll('[data-item]').forEach(button => {
  button.onclick = async () => {
    const items = await catalog
    const series = button.dataset.series
    const keys = series ? Array.from(document.querySelectorAll('[data-series]'), el => el.dataset.item) : items.map(item => item[0])
    sequence = keys.map(key => items.findIndex(item => item[0] === key))
    await display(keys.indexOf(button.dataset.item))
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
const form = find('.form form')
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

// Guided enquiry. Keep replies in this page until the visitor chooses WhatsApp.
const chat = find('#chat')
const launcher = find('#launcher')
const reply = find('#reply')
const question = find('#question')
const answers = find('#answers')
const restart = find('#restart')
const input = reply.querySelector('input')
let step = 0
let details = []
const questions = [
  ['Requirement', 'What are you looking for?', ['Chaukhat', 'Jangla', 'Elevation', 'More']],
  ['Stone', 'Which stone would you like?', ['Jodhpur', 'Bijoliya', 'Rajasthan Black', 'P White', 'Help me choose']],
  ['Order', 'Is this for a home or a trade order?', ['Home', 'Commercial', 'Wholesale']],
  ['Size and quantity', 'What size and how many? Include units if you know them.', ['Decide later']],
  ['Location', 'Which town or city is the project in?', []],
  ['Name', 'What should we call you?', ['Skip']]
]
function openChat(open) {
  chat.hidden = !open
  launcher.setAttribute('aria-expanded', String(open))
  try { sessionStorage.setItem('assistant', open ? 'open' : 'closed') } catch {}
}
function renderStep() {
  answers.replaceChildren()
  restart.hidden = step === 0
  reply.hidden = step === questions.length
  if (step === questions.length) {
    const summary = details.join('\n')
    question.textContent = 'Review your enquiry\n' + summary
    const send = document.createElement('a')
    send.href = find('.whatsapp').href + '?text=' + encodeURIComponent('Hello Ganpati Sandstone, please quote for:\n' + summary)
    send.textContent = 'Continue to WhatsApp →'
    answers.append(send)
    return
  }
  const [,prompt,choices] = questions[step]
  question.textContent = prompt
  input.placeholder = ['Or type your requirement', 'Other material', 'Your project type', 'e.g. 2 frames, 3 × 7 ft', 'City or town', 'Your name'][step]
  input.value = ''
  showChoices(choices)
}
function showChoices(choices) {
  answers.replaceChildren()
  for (const choice of choices) {
    const button = document.createElement('button')
    button.textContent = choice
    button.onclick = () => {
      if (choice === 'More') showChoices(['Pravesh Dwar','Stone Pillars','Stone Temple','CNC Jali','Stone supply'])
      else answer(choice)
    }
    answers.append(button)
  }
}
function answer(value) {
  if (!value || step >= questions.length) return
  if (value !== 'Skip') details.push(questions[step][0] + ': ' + value)
  step++
  renderStep()
}
reply.onsubmit = event => {
  event.preventDefault()
  answer(input.value.trim())
}
restart.onclick = () => {
  step = 0
  details = []
  renderStep()
}
function expandAssistant() {
  chat.classList.remove('compact')
  openChat(true)
}
find('#welcome').onclick = expandAssistant
launcher.onclick = () => {
  if (chat.hidden || chat.classList.contains('compact')) expandAssistant()
  else openChat(false)
}
find('#dismiss').onclick = () => {
  openChat(false)
  launcher.focus()
}
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !dialog.open && !chat.hidden) openChat(false)
})
renderStep()
let welcome = !!hero
try { welcome = welcome && sessionStorage.getItem('assistant') === null } catch {}
if (welcome) {
  chat.classList.toggle('compact', matchMedia('(max-width: 900px)').matches)
  openChat(true)
}

