import api from "./axios"
export const getReadings = (sensor_id, sensor_type) => api.get("/api/readings", { params: { ...(sensor_id && { sensor_id }), ...(sensor_type && { sensor_type }) } }).then(r => r.data)
export const getLatestReadings = () => api.get("/api/readings/latest").then(r => r.data)
