import { useQuery } from "@tanstack/react-query"
import { Activity, AlertTriangle, Radio, Zap } from "lucide-react"
import { Bar, BarChart, CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts"
import { getSummary, getTimeseries } from "../api/analytics"
import { getSensors } from "../api/sensors"
import { SensorMap } from "../components/SensorMap"
import { SensorTypeIcon } from "../components/SensorTypeIcon"
import { StatCard } from "../components/StatCard"
import { useLiveSensors } from "../hooks/useLiveSensors"

const tick=v=>new Date(v).toLocaleTimeString([],{hour:"2-digit"})
export function DashboardPage(){
  const summary=useQuery({queryKey:["summary"],queryFn:getSummary,refetchInterval:30000})
  const sensors=useQuery({queryKey:["sensors"],queryFn:()=>getSensors(),refetchInterval:30000})
  const energy=useQuery({queryKey:["timeseries","ENERGY"],queryFn:()=>getTimeseries("ENERGY",24),refetchInterval:30000})
  const traffic=useQuery({queryKey:["timeseries","TRAFFIC"],queryFn:()=>getTimeseries("TRAFFIC",24),refetchInterval:30000})
  const live=useLiveSensors(); const s=summary.data||{}
  return <Page title="City operations dashboard" subtitle="Live intelligence across Greater Kuala Lumpur">
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4"><StatCard title="Total Sensors" value={s.total_sensors} icon={Radio}/><StatCard title="Open Alerts" value={live.openAlerts||s.open_alerts} icon={AlertTriangle} color="text-red-400"/><StatCard title="Anomalies Detected" value={live.anomalyCount||s.total_anomalies} icon={Zap} color="text-orange-400"/><StatCard title="Active Sensors" value={s.active_sensors} icon={Activity}/></div>
    <div className="mt-5 grid gap-5 xl:grid-cols-[3fr_2fr]"><SensorMap sensors={sensors.data} readings={live.readings}/><Panel title="Latest readings"><div className="space-y-2">{live.readings.slice(0,8).map(r=><div key={r.id} className="flex items-center justify-between rounded-lg bg-white/[.03] p-3"><div><SensorTypeIcon type={r.sensor_type} compact/><p className="mt-1 text-xs text-text-secondary">{r.sensor_name}</p></div><div className="text-right font-bold">{Number(r.value).toFixed(1)} <small className="text-text-secondary">{r.unit}</small></div></div>)}</div></Panel></div>
    <div className="mt-5 grid gap-5 lg:grid-cols-2"><ChartPanel title="Energy · last 24 hours"><ResponsiveContainer width="100%" height="100%"><LineChart data={energy.data||[]}><CartesianGrid stroke="#1a2e1a"/><XAxis dataKey="timestamp" tickFormatter={tick} stroke="#6b8a6b"/><YAxis stroke="#6b8a6b"/><Tooltip/><Line dataKey="average" stroke="#10B981" strokeWidth={3} dot={false}/></LineChart></ResponsiveContainer></ChartPanel><ChartPanel title="Traffic · last 24 hours"><ResponsiveContainer width="100%" height="100%"><BarChart data={traffic.data||[]}><CartesianGrid stroke="#1a2e1a"/><XAxis dataKey="timestamp" tickFormatter={tick} stroke="#6b8a6b"/><YAxis stroke="#6b8a6b"/><Tooltip/><Bar dataKey="average" fill="#F59E0B" radius={[4,4,0,0]}/></BarChart></ResponsiveContainer></ChartPanel></div>
  </Page>
}
export function Page({title,subtitle,children}){return <main className="mx-auto max-w-[1600px] p-4 md:p-7"><header className="mb-7"><h1 className="text-3xl font-extrabold">{title}</h1><p className="mt-1 text-sm text-text-secondary">{subtitle}</p></header>{children}</main>}
export function Panel({title,children}){return <section className="rounded-xl border border-surface-border bg-surface-card p-5"><h2 className="mb-4 font-bold">{title}</h2>{children}</section>}
export function ChartPanel({title,children}){return <Panel title={title}><div className="h-72">{children}</div></Panel>}
