import { useState } from "react"
import { Link, useLocation, useNavigate } from "react-router-dom"
import { login as loginRequest } from "../api/auth"
import { useAuth } from "../context/auth-context"

export function LoginPage() {
  const [email,setEmail]=useState("admin"); const [password,setPassword]=useState("password123"); const [error,setError]=useState("")
  const auth=useAuth(); const navigate=useNavigate(); const location=useLocation()
  const submit=async e=>{e.preventDefault();setError("");try{const data=await loginRequest(email,password);auth.login(data.access_token);navigate(location.state?.from?.pathname||"/dashboard")}catch{setError("Unable to sign in. Check the API and credentials.")}}
  return <AuthCard title="Welcome back" subtitle="Sign in to the UrbanPulse command centre"><form onSubmit={submit} className="space-y-4"><Field label="Email or username" value={email} setValue={setEmail}/><Field label="Password" type="password" value={password} setValue={setPassword}/>{error&&<p className="text-xs text-red-400">{error}</p>}<button className="w-full rounded-lg bg-brand px-4 py-3 font-bold text-white hover:bg-brand-dark">Sign in</button><p className="text-center text-xs text-text-secondary">New operator? <Link className="text-brand" to="/register">Create account</Link></p></form></AuthCard>
}
export function AuthCard({title,subtitle,children}){return <main className="grid min-h-[calc(100vh-100px)] place-items-center p-4"><section className="w-full max-w-md rounded-xl border border-surface-border bg-surface-card p-8 shadow-[0_0_60px_rgba(16,185,129,.08)]"><div className="mb-6 h-1 w-16 rounded bg-brand"/><h1 className="text-3xl font-extrabold">{title}</h1><p className="mb-7 mt-2 text-sm text-text-secondary">{subtitle}</p>{children}</section></main>}
export function Field({label,type="text",value,setValue}){return <label className="block text-xs font-semibold text-text-secondary">{label}<input required type={type} value={value} onChange={e=>setValue(e.target.value)} className="mt-2 w-full rounded-lg border border-surface-border bg-surface px-4 py-3 text-text-primary outline-none focus:border-brand"/></label>}
