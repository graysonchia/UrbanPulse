import { Activity, Bell, ChartNoAxesCombined, Gauge, LogIn, LogOut, RadioTower, UserPlus } from "lucide-react"
import { NavLink } from "react-router-dom"
import { useAuth } from "../context/auth-context"

const links = [["/dashboard", "Dashboard", Gauge], ["/sensors", "Sensors", RadioTower], ["/readings", "Readings", Activity], ["/alerts", "Alerts", Bell], ["/forecast", "Forecast", ChartNoAxesCombined]]
export function Navbar() {
  const { token, user, logout } = useAuth()
  return <nav className="sticky top-0 z-40 border-b border-surface-border bg-surface/95 backdrop-blur">
    <div className="mx-auto flex max-w-[1600px] items-center gap-4 px-4 py-3">
      <NavLink to="/dashboard" className="mr-3 text-lg font-extrabold text-brand">🏙️ UrbanPulse</NavLink>
      <div className="flex flex-1 gap-1 overflow-x-auto">
        {links.map(([to, label, Icon]) => <NavLink key={to} to={to} className={({isActive}) => `flex items-center gap-1.5 rounded-lg px-3 py-2 text-xs font-semibold ${isActive ? "bg-brand/15 text-brand" : "text-text-secondary hover:text-text-primary"}`}><Icon size={15}/>{label}</NavLink>)}
      </div>
      <div className="flex items-center gap-2 text-xs">
        {token ? <><span className="hidden text-text-secondary md:block">{user?.username || user?.sub?.slice(0, 8) || "Operator"}</span><button onClick={logout} className="flex items-center gap-1 text-text-secondary hover:text-white"><LogOut size={15}/> Logout</button></> :
          <><NavLink to="/login" className="flex items-center gap-1 text-text-secondary"><LogIn size={15}/> Login</NavLink><NavLink to="/register" className="hidden items-center gap-1 text-brand sm:flex"><UserPlus size={15}/> Register</NavLink></>}
      </div>
    </div>
  </nav>
}
