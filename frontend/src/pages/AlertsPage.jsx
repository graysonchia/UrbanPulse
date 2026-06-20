import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query"
import { useState } from "react"
import { getAlerts, updateAlertStatus } from "../api/alerts"
import { AlertTable } from "../components/AlertTable"
import { Page } from "./DashboardPage"
const statuses=["","OPEN","ACKNOWLEDGED","RESOLVED"], severities=["","LOW","MEDIUM","HIGH","CRITICAL"]
export function AlertsPage(){const [status,setStatus]=useState("");const [severity,setSeverity]=useState("");const qc=useQueryClient();const alerts=useQuery({queryKey:["alerts",status,severity],queryFn:()=>getAlerts(status,severity),refetchInterval:20000});const mutation=useMutation({mutationFn:({id,value})=>updateAlertStatus(id,value),onSuccess:()=>qc.invalidateQueries({queryKey:["alerts"]})});const all=alerts.data||[]
return <Page title="Alert operations" subtitle="Acknowledge and resolve detected city incidents"><div className="mb-5 flex flex-wrap gap-2">{statuses.map(s=><button key={s} onClick={()=>setStatus(s)} className={`rounded-lg px-3 py-2 text-xs font-bold ${status===s?"bg-brand text-white":"bg-surface-card text-text-secondary"}`}>{s||"ALL"} <span className="ml-1 opacity-60">{s?all.filter(a=>a.status===s).length:all.length}</span></button>)}<select value={severity} onChange={e=>setSeverity(e.target.value)} className="ml-auto rounded-lg border border-surface-border bg-surface-card px-3 text-xs">{severities.map(s=><option key={s} value={s}>{s||"ALL SEVERITIES"}</option>)}</select></div><AlertTable alerts={all} onStatusChange={(id,value)=>mutation.mutate({id,value})}/></Page>}
