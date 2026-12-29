const mode = document.getElementById('mode')
function applyMode() {
  const dark = document.documentElement.dataset.mode === 'dark'
  mode.textContent = dark ? 'Light mode' : 'Dark mode'
}
mode.onclick = () => {
  const root = document.documentElement
  root.dataset.mode = root.dataset.mode === 'dark' ? 'light' : 'dark'
  applyMode()
  localStorage.setItem('au-mode', root.dataset.mode)
}
applyMode()
