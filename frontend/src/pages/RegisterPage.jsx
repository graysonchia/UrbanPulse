import { useState } from "react"
import { Link, useNavigate } from "react-router-dom"
import { login, register } from "../api/auth"
import { useAuth } from "../context/auth-context"
import { AuthCard, Field } from "./LoginPage"

export function RegisterPage(){
  const [username,setUsername]=useState("");const [email,setEmail]=useState("");const [password,setPassword]=useState("");const [error,setError]=useState("");const auth=useAuth();const navigate=useNavigate()
  const submit=async e=>{e.preventDefault();setError("");try{await register(username,email,password);const data=await login(email,password);auth.login(data.access_token);navigate("/dashboard")}catch(err){setError(err.response?.data?.detail||"Registration failed.")}}
  return <AuthCard title="Create operator account" subtitle="Join the UrbanPulse monitoring network"><form onSubmit={submit} className="space-y-4"><Field label="Username" value={username} setValue={setUsername}/><Field label="Email" type="email" value={email} setValue={setEmail}/><Field label="Password" type="password" value={password} setValue={setPassword}/>{error&&<p className="text-xs text-red-400">{error}</p>}<button className="w-full rounded-lg bg-brand px-4 py-3 font-bold text-white hover:bg-brand-dark">Register</button><p className="text-center text-xs text-text-secondary">Already registered? <Link className="text-brand" to="/login">Sign in</Link></p></form></AuthCard>
}
