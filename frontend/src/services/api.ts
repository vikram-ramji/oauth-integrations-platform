import axios from "axios";

const BACKEND_API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

const api = axios.create({
  baseURL: BACKEND_API_BASE_URL,
});

export const authorizeIntegration = (integrationType: string, data: FormData) => {
  return api.post(`/${integrationType.toLowerCase()}/authorize`, data);
};

export const getCredentials = (integrationType: string, data: FormData) => {
  return api.post(`/${integrationType.toLowerCase()}/credentials`, data);
};

export const loadData = (integrationType: string, data: FormData) => {
  return api.post(`/${integrationType.toLowerCase()}/load`, data);
};
