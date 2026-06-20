import api from "./axios"
export const getSensors = (sensor_type, location) => api.get("/api/sensors", { params: { ...(sensor_type && { sensor_type }), ...(location && { location }) } }).then(r => r.data)
export const getSensor = (id) => api.get(`/api/sensors/${id}`).then(r => r.data)
