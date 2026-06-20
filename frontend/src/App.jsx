import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"
import { LiveSensorTicker } from "./components/LiveSensorTicker"
import { Navbar } from "./components/Navbar"
import { ProtectedRoute } from "./components/ProtectedRoute"
import { AuthProvider } from "./context/AuthContext"
import { AlertsPage } from "./pages/AlertsPage"
import { DashboardPage } from "./pages/DashboardPage"
import { ForecastPage } from "./pages/ForecastPage"
import { LoginPage } from "./pages/LoginPage"
import { ReadingsPage } from "./pages/ReadingsPage"
import { RegisterPage } from "./pages/RegisterPage"
import { SensorsPage } from "./pages/SensorsPage"

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1, staleTime: 10000 } } })
const protectedPage = (page) => <ProtectedRoute>{page}</ProtectedRoute>

export default function App() {
  return <QueryClientProvider client={queryClient}><AuthProvider><BrowserRouter>
    <Navbar/><LiveSensorTicker/>
    <Routes>
      <Route path="/" element={<Navigate to="/dashboard" replace/>}/>
      <Route path="/login" element={<LoginPage/>}/>
      <Route path="/register" element={<RegisterPage/>}/>
      <Route path="/dashboard" element={protectedPage(<DashboardPage/>)}/>
      <Route path="/sensors" element={protectedPage(<SensorsPage/>)}/>
      <Route path="/readings" element={protectedPage(<ReadingsPage/>)}/>
      <Route path="/alerts" element={protectedPage(<AlertsPage/>)}/>
      <Route path="/forecast" element={protectedPage(<ForecastPage/>)}/>
      <Route path="*" element={<Navigate to="/dashboard" replace/>}/>
    </Routes>
  </BrowserRouter></AuthProvider></QueryClientProvider>
}
