import axios from "axios";
const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000/api";

export const apiStart = (payload) => axios.post(`${API_BASE}/start`, payload).then(r=>r.data);
export const apiGenerate = (payload) => axios.post(`${API_BASE}/generate`, payload).then(r=>r.data);
export const apiCountries = () => axios.get(`${API_BASE}/countries`).then(r=>r.data);
export const apiPlaces = (country_code) => axios.get(`${API_BASE}/places`, { params: { country_code } }).then(r=>r.data);
export const apiBook = (payload) => axios.post(`${API_BASE}/book`, payload).then(r=>r.data);
