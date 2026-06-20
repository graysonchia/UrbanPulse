import { SeverityBadge } from "./SeverityBadge"
export function AlertTable({ alerts = [], onStatusChange }) {
  return <div className="overflow-x-auto rounded-xl border border-surface-border"><table className="w-full min-w-[950px] text-left text-xs">
    <thead className="bg-white/[.03] text-text-secondary"><tr>{["Sensor","Alert Type","Severity","Message","Status","Time","Action"].map(h=><th key={h} className="px-4 py-3">{h}</th>)}</tr></thead>
    <tbody>{alerts.map(a=><tr key={a.id} className="border-t border-surface-border"><td className="px-4 py-3">{a.sensor_name || a.sensor_id.slice(0,8)}</td><td className="px-4 py-3">{a.alert_type.replace("_"," ")}</td><td className="px-4 py-3"><SeverityBadge severity={a.severity}/></td><td className="max-w-sm px-4 py-3">{a.message}</td><td className="px-4 py-3 font-semibold">{a.status}</td><td className="px-4 py-3 text-text-secondary">{new Date(a.created_at).toLocaleString()}</td><td className="px-4 py-3"><select value={a.status} onChange={e=>onStatusChange(a.id,e.target.value)} className="rounded border border-surface-border bg-surface px-2 py-1">{["OPEN","ACKNOWLEDGED","RESOLVED"].map(s=><option key={s}>{s}</option>)}</select></td></tr>)}</tbody>
  </table></div>
}
