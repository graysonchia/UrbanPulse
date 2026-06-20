import { useEffect, useState } from "react"

export function useLiveSensors() {
  const [data, setData] = useState({ readings: [], openAlerts: 0, anomalyCount: 0, timestamp: null })
  useEffect(() => {
    let socket
    let timer
    let active = true
    const connect = () => {
      socket = new WebSocket("ws://localhost:8005/ws/sensors")
      socket.onmessage = (event) => {
        const message = JSON.parse(event.data)
        setData({ readings: message.readings || [], openAlerts: message.open_alerts || 0, anomalyCount: message.anomaly_count || 0, timestamp: message.timestamp })
      }
      socket.onclose = () => { if (active) timer = setTimeout(connect, 3000) }
    }
    connect()
    return () => { active = false; clearTimeout(timer); socket?.close() }
  }, [])
  return data
}
