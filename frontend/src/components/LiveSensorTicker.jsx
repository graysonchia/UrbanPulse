import { useLiveSensors } from "../hooks/useLiveSensors"
const colors = { WEATHER: "text-blue-400", AIR_QUALITY: "text-emerald-400", TRAFFIC: "text-yellow-400", ENERGY: "text-orange-400" }
export function LiveSensorTicker() {
  const { readings } = useLiveSensors()
  if (!readings.length) return <div className="border-b border-surface-border bg-surface-card px-4 py-2 text-center text-xs text-text-secondary">📡 Connecting to live sensor stream…</div>
  const items = [...readings, ...readings]
  return <div className="overflow-hidden border-b border-surface-border bg-surface-card py-2">
    <div className="ticker-track flex w-max gap-10 whitespace-nowrap">
      {items.map((r, i) => <span key={`${r.id}-${i}`} className={`text-xs font-semibold ${colors[r.sensor_type]}`}>📡 {r.sensor_name}: {Number(r.value).toFixed(1)} {r.unit} {r.location ? `@ ${r.location.replaceAll("_", " ")}` : ""}</span>)}
    </div>
  </div>
}
