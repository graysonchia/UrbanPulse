import api from "./axios"
export const getAlerts = (status, severity) => api.get("/api/alerts", { params: { ...(status && { status }), ...(severity && { severity }) } }).then(r => r.data)
export const updateAlertStatus = (id, status) => api.patch(`/api/alerts/${id}/status`, { status }).then(r => r.data)
