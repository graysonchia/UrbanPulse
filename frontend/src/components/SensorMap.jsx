const colors = { WEATHER: "#3B82F6", AIR_QUALITY: "#10B981", TRAFFIC: "#F59E0B", ENERGY: "#F97316" }
const x = lng => 35 + ((lng - 101.45) / .30) * 530
const y = lat => 285 - ((lat - 2.85) / .35) * 245
export function SensorMap({ sensors = [], readings = [] }) {
  const latest = Object.fromEntries(readings.map(r => [r.sensor_id, r]))
  return <div className="rounded-xl border border-surface-border bg-surface-card p-4">
    <div className="mb-3 flex items-center justify-between"><h2 className="font-bold">Klang Valley sensor map</h2><span className="text-xs text-text-secondary">{sensors.length} endpoints</span></div>
    <svg viewBox="0 0 600 320" className="w-full rounded-lg bg-[#0d150d]">
      <path d="M65 260 C110 200 135 105 245 65 C330 35 450 72 535 145 C500 230 415 278 305 285 C195 292 105 285 65 260Z" fill="#132313" stroke="#254625" strokeWidth="2"/>
      <path d="M125 232 Q260 145 475 128 M185 274 Q302 172 502 196 M250 68 Q280 150 290 284" fill="none" stroke="#1b351b" strokeWidth="3"/>
      {sensors.map(sensor => {
        const reading = latest[sensor.id]
        return <g key={sensor.id}><circle cx={x(sensor.longitude)} cy={y(sensor.latitude)} r="5" fill={colors[sensor.sensor_type]} className={reading?.is_anomaly ? "sensor-pulse" : ""}><title>{sensor.name}{reading ? ` · ${Number(reading.value).toFixed(1)} ${reading.unit}` : ""}</title></circle></g>
      })}
    </svg>
    <div className="mt-3 flex flex-wrap gap-4">{Object.entries(colors).map(([type,color]) => <span key={type} className="flex items-center gap-1.5 text-[10px] text-text-secondary"><i className="h-2 w-2 rounded-full" style={{background:color}}/>{type.replace("_"," ")}</span>)}</div>
  </div>
}
