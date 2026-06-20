import axios from "axios"

const api = axios.create({ baseURL: "http://localhost:8005" })
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("urbanpulse_token")
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
export default api
