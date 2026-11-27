const pad = (n) => String(n).padStart(2, '0')

// A value for <input type="datetime-local">, in the browser's local time
export function localInputValue(date) {
  return (
    `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` +
    `T${pad(date.getHours())}:${pad(date.getMinutes())}`
  )
}

// An ISO timestamp from the API, shown in the viewer's own local time
export function formatDateTime(iso) {
  return new Date(iso).toLocaleString([], { dateStyle: 'medium', timeStyle: 'short' })
}