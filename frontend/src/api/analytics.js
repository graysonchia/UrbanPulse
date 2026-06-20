import api from "./axios"
export const getSummary = () => api.get("/api/analytics/summary").then(r => r.data)
export const getTimeseries = (sensor_type, hours) => api.get("/api/analytics/timeseries", { params: { sensor_type, hours } }).then(r => r.data)
export const getMLResult = (result_type) => api.get("/api/analytics/ml-results", { params: { result_type } }).then(r => r.data)
