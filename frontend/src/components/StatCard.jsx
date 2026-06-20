export function StatCard({ title, value, subtitle, icon: Icon, color = "text-brand" }) {
  return <div className="rounded-xl border border-surface-border bg-surface-card p-5 shadow-[0_0_28px_rgba(16,185,129,.04)]">
    <div className={`mb-4 grid h-10 w-10 place-items-center rounded-lg bg-white/5 ${color}`}><Icon size={21}/></div>
    <p className="text-3xl font-extrabold">{value ?? "—"}</p><p className="mt-1 text-sm font-semibold">{title}</p>
    {subtitle && <p className="mt-1 text-xs text-text-secondary">{subtitle}</p>}
  </div>
}
