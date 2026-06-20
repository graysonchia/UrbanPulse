export function ReadingsTable({ readings = [], sensors = [] }) {
  const sensorMap = Object.fromEntries(sensors.map(s => [s.id, s]))
  return <div className="overflow-x-auto rounded-xl border border-surface-border"><table className="w-full min-w-[900px] text-left text-xs">
    <thead className="bg-white/[.03] text-text-secondary"><tr>{["Sensor","Type","Location","Value","Unit","Quality","Anomaly","Time"].map(h => <th key={h} className="px-4 py-3">{h}</th>)}</tr></thead>
    <tbody>{readings.map(r => { const s = sensorMap[r.sensor_id] || r; const q = Math.round(r.quality_score*100); return <tr key={r.id} className="border-t border-surface-border">
      <td className="px-4 py-3 font-semibold">{r.sensor_name || s.name || r.sensor_id.slice(0,8)}</td><td className="px-4 py-3">{r.sensor_type || s.sensor_type || "—"}</td><td className="px-4 py-3">{(r.location || s.location || "—").replaceAll("_"," ")}</td><td className="px-4 py-3 font-bold">{Number(r.value).toFixed(1)}</td><td className="px-4 py-3 text-text-secondary">{r.unit}</td>
      <td className="px-4 py-3"><div className="h-1.5 w-24 rounded bg-white/10"><div className={`h-full rounded ${q>80?"bg-brand":q>65?"bg-yellow-400":"bg-red-400"}`} style={{width:`${q}%`}}/></div><span className="text-[9px] text-text-secondary">{q}%</span></td>
      <td className="px-4 py-3"><span className={`inline-block h-2.5 w-2.5 rounded-full ${r.is_anomaly?"animate-pulse bg-red-500":"bg-slate-600"}`}/></td><td className="px-4 py-3 text-text-secondary">{new Date(r.recorded_at).toLocaleString()}</td>
    </tr>})}</tbody>
  </table></div>
}
