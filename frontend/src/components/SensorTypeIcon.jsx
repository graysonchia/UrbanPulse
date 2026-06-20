import { Car, Cloud, Wind, Zap } from "lucide-react"
const data = { WEATHER: [Cloud, "text-blue-400", "Weather"], AIR_QUALITY: [Wind, "text-emerald-400", "Air quality"], TRAFFIC: [Car, "text-yellow-400", "Traffic"], ENERGY: [Zap, "text-orange-400", "Energy"] }
export function SensorTypeIcon({ type, compact = false }) {
  const [Icon, color, label] = data[type] || data.WEATHER
  return <span className={`inline-flex items-center gap-2 font-semibold ${color}`}><Icon size={compact ? 16 : 20}/>{!compact && <span className="text-xs">{label}</span>}</span>
}
