document.documentElement.lang = navigator.language
document.title = navigator.language.startsWith('ru') ? 'Новая вкладка' : 'New Tab'

const clock = document.querySelector('time')
const day = document.querySelector('#day')
let timer
function update() {
  clearTimeout(timer)
  const now = new Date()
  clock.textContent = clock.dateTime = now.toLocaleTimeString(navigator.languages, {
    hour: '2-digit', minute: '2-digit', hourCycle: 'h23'
  })
  day.textContent = now.toLocaleDateString(navigator.languages, {
    weekday: 'long', day: 'numeric', month: 'long'
  })
  if (!document.hidden) timer = setTimeout(update, 60000 - Date.now() % 60000 + 10)
}
document.addEventListener('visibilitychange', update)
window.addEventListener('pageshow', update)
window.addEventListener('focus', update)
update()
