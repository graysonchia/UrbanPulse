import api from "./axios"
export const login = (email, password) => api.post("/api/auth/login", new URLSearchParams({ username: email, password }), { headers: { "Content-Type": "application/x-www-form-urlencoded" } }).then(r => r.data)
export const register = (username, email, password) => api.post("/api/auth/register", { username, email, password }).then(r => r.data)
