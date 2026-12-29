const form = document.querySelector('#filters')
const [search, subject, provider] = form.elements
const entries = Array.from(document.querySelectorAll('article'), node => ({
  node, topics: node.dataset.topics.split('|'), provider: node.dataset.provider,
  text: [node.textContent, node.dataset.provider, node.dataset.topics].join(' ').toLowerCase()
}))
function options(select, values) {
  for (const value of [...new Set(values)].sort()) select.add(new Option(value, value))
}
options(subject, entries.flatMap(entry => entry.topics))
options(provider, entries.map(entry => entry.provider))
function filter() {
  const words = search.value.trim().toLowerCase().split(/\s+/)
  let count = 0
  for (const entry of entries) {
    entry.node.hidden = (provider.value && provider.value !== entry.provider) ||
      (subject.value && !entry.topics.includes(subject.value)) ||
      !words.every(word => entry.text.includes(word))
    if (!entry.node.hidden) count++
  }
  document.querySelector('output').value = count
    ? count + (count === 1 ? ' resource' : ' resources')
    : 'No matches. Try another term or reset the filters.'
}
form.hidden = false
form.onsubmit = event => event.preventDefault()
form.oninput = filter
form.onreset = () => requestAnimationFrame(filter)
filter()
