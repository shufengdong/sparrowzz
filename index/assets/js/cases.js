(() => {
  const dialog = document.querySelector('.ec-viewer')
  if (!dialog || typeof dialog.showModal !== 'function') return
  const viewport = dialog.querySelector('.ec-window')
  const picture = viewport.querySelector('img')
  const zoom = dialog.querySelector('[data-zoom]')
  const label = dialog.querySelector('.ec-bar span')
  const toggle = (x = .5, y = .5) => {
    const expanded = dialog.classList.toggle('ec-expanded')
    zoom.textContent = expanded ? '适应窗口' : '放大图片'
    zoom.setAttribute('aria-pressed', String(expanded))
    viewport.scrollLeft = expanded ? x * picture.width - viewport.clientWidth / 2 : 0
    viewport.scrollTop = expanded ? y * picture.height - viewport.clientHeight / 2 : 0
  }
  document.addEventListener('click', event => {
    const link = event.target.closest('a.ec-zoom, a.ec-source')
    if (!link || event.button || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return
    event.preventDefault()
    const img = link.querySelector('img')
    const diagram = img && link.closest('.ec-architecture')
    const bounds = diagram && img.getBoundingClientRect()
    const alt = img ? img.alt : link.getAttribute('aria-label')
    dialog.classList.remove('ec-expanded')
    dialog.style.setProperty('--display-width', link.dataset.width + 'px')
    dialog.style.setProperty('--zoom-width', diagram ? (innerWidth < 700 ? '1500px' : '2220px') : Math.min(4500, Math.max(1200, Number(link.dataset.width) * (link.dataset.vector ? 2.8 : 1.5))) + 'px')
    zoom.textContent = '放大图片'
    zoom.setAttribute('aria-pressed', 'false')
    picture.alt = alt
    label.textContent = alt
    picture.src = link.href
    dialog.showModal()
    viewport.scrollTo(0, 0)
    if (diagram) {
      const x = event.detail ? (event.clientX - bounds.left) / bounds.width : .5
      const y = event.detail ? (event.clientY - bounds.top) / bounds.height : .5
      picture.decode().then(() => {
        if (dialog.open && picture.src === link.href && !dialog.classList.contains('ec-expanded')) toggle(x, y)
      }).catch(() => {})
    }
  })
  zoom.addEventListener('click', () => toggle())
  picture.addEventListener('click', event => {
    const bounds = picture.getBoundingClientRect()
    toggle((event.clientX - bounds.left) / bounds.width, (event.clientY - bounds.top) / bounds.height)
  })
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close())
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close() })
  dialog.addEventListener('close', () => picture.removeAttribute('src'))
  window.addEventListener('hashchange', () => { if (dialog.open) dialog.close() })
})()
