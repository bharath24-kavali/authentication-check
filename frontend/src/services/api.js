import axios from 'axios';

const client = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    'https://authentication-check-production.up.railway.app/api',
  timeout: 15000,
});
export async function fetchDashboardSummary() {
  const { data } = await client.get('/security/dashboard/summary');
  return data;
}

export async function fetchTimeline() {
  const { data } = await client.get('/security/dashboard/timeline');
  return data;
}

export async function fetchActivity() {
  const { data } = await client.get('/security/dashboard/activity');
  return data;
}

export async function fetchDistribution() {
  const { data } = await client.get('/security/dashboard/distribution');
  return data;
}

export async function fetchBrowsers() {
  const { data } = await client.get('/security/dashboard/browsers');
  return data;
}

export async function fetchCountries() {
  const { data } = await client.get('/security/dashboard/countries');
  return data;
}

export async function fetchHeatmap() {
  const { data } = await client.get('/security/dashboard/heatmap');
  return data;
}

export async function fetchAlerts() {
  const { data } = await client.get('/security/dashboard/alerts');
  return data;
}

export async function fetchStatistics() {
  const { data } = await client.get('/security/dashboard/statistics');
  return data;
}

export async function fetchTrustedDevices() {
  const { data } = await client.get('/security/dashboard/devices');
  return data;
}

export async function fetchAuditLogs() {
  const { data } = await client.get('/security/audit-logs');
  return data;
}

export async function fetchModelStatus() {
  const { data } = await client.get('/security/dashboard/model-status');
  return data;
}

export async function submitLogin(payload) {
  const { data } = await client.post('/auth/login', payload);
  return data;
}

export async function submitRegister(payload) {
  const { data } = await client.post('/auth/register', payload);
  return data;
}

export async function verifyMfa(payload) {
  const { data } = await client.post('/auth/verify-mfa', payload);
  return data;
}

export async function verifyCaptcha(payload) {
  const { data } = await client.post('/auth/verify-captcha', payload);
  return data;
}

export async function generateCaptcha() {
  const { data } = await client.get('/auth/captcha/generate');
  return data;
}

export async function sendChat(question) {
  const { data } = await client.post('/security/chatbot', { question });
  return data;
}

export async function assessRisk(payload) {
  const { data } = await client.post('/security/assess-risk', payload);
  return data;
}

export default client;
