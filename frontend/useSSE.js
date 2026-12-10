import { onScopeDispose, ref } from 'vue'

/**
 * Minimal SSE composable.
 * - Sends Last-Event-ID header on reconnect.
 * - Parses id/event/data frames split by blank line.
 * - AbortController propagates cancellation to the server connection.
 */
export function useSSE(url, { streamId = 'demo', onEvent } = {}) {
  const connected = ref(false)
  const lastEventId = ref('')
  const error = ref(null)
  let controller = null

  const connect = async () => {
    controller = new AbortController()
    const headers = lastEventId.value
      ? { 'Last-Event-ID': lastEventId.value }
      : {}

    try {
      const res = await fetch(
        `${url}?stream_id=${encodeURIComponent(streamId)}`,
        { headers, signal: controller.signal },
      )
      if (!res.ok) throw new Error(`SSE failed: ${res.status}`)
      if (!res.body) throw new Error('SSE response has no body')

      connected.value = true
      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })

        let splitAt = buffer.indexOf('\n\n')
        while (splitAt !== -1) {
          const frame = buffer.slice(0, splitAt)
          buffer = buffer.slice(splitAt + 2)

          let id = ''
          let event = 'message'
          let data = ''
          for (const line of frame.split('\n')) {
            if (line.startsWith('id: ')) id = line.slice(4)
            else if (line.startsWith('event: ')) event = line.slice(7)
            else if (line.startsWith('data: ')) data += line.slice(6)
          }

          if (id) lastEventId.value = id
          if (data) {
            try {
              onEvent?.({ id, event, data: JSON.parse(data) })
            } catch {
              onEvent?.({ id, event, data })
            }
          }
          splitAt = buffer.indexOf('\n\n')
        }
      }
    } catch (err) {
      if (err?.name !== 'AbortError') error.value = err
    } finally {
      connected.value = false
    }
  }

  const close = () => controller?.abort()

  onScopeDispose(close)
  return { connected, lastEventId, error, connect, close }
}
