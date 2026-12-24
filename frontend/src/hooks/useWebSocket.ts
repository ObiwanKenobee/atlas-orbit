import { useEffect, useRef } from 'react'
import { useStore } from '../store'
import type { SimMetrics, Topology, SimEvent } from '../types'

export function useWebSocket() {
  const { token, setMetrics, setTopology, addEvent, setWsConnected } = useStore()
  const wsRef = useRef<WebSocket | null>(null)

  useEffect(() => {
    if (!token) return

    const connect = () => {
      const ws = new WebSocket(`ws://localhost:8000/api/v1/ws/events`)
      wsRef.current = ws

      ws.onopen = () => {
        setWsConnected(true)
        // Send a ping every 20s to keep alive
        const ping = setInterval(() => ws.readyState === WebSocket.OPEN && ws.send('ping'), 20000)
        ws.onclose = () => { clearInterval(ping); setWsConnected(false); setTimeout(connect, 3000) }
      }

      ws.onmessage = (msg) => {
        try {
          const { type, data } = JSON.parse(msg.data)
          if (type === 'tick') {
            setMetrics(data.metrics as SimMetrics)
            setTopology(data.topology as Topology)
          } else {
            addEvent({ sim_time: data.sim_time ?? 0, type, detail: data } as SimEvent)
          }
        } catch { /* ignore malformed */ }
      }

      ws.onerror = () => ws.close()
    }

    connect()
    return () => wsRef.current?.close()
  }, [token])
}
