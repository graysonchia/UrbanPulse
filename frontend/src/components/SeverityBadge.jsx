const styles = { LOW: "bg-emerald-500/15 text-emerald-400", MEDIUM: "bg-yellow-500/15 text-yellow-400", HIGH: "bg-orange-500/15 text-orange-400", CRITICAL: "bg-red-500/15 text-red-400" }
export function SeverityBadge({ severity }) { return <span className={`rounded-full px-2 py-1 text-[10px] font-bold ${styles[severity] || styles.LOW}`}>{severity}</span> }
