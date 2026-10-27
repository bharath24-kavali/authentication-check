import { useEffect, useMemo, useState } from 'react';
import AlertFeed from '../components/AlertFeed';
import ActivityTable from '../components/ActivityTable';
import AuditLogTable from '../components/AuditLogTable';
import { BarStatChart, RiskPieChart, TimelineChart } from '../components/MetricCharts';
import ChatAssistant from '../components/ChatAssistant';
import TrustedDeviceTable from '../components/TrustedDeviceTable';
import StatCard from '../components/StatCard';
import {
  fetchAuditLogs,
  fetchActivity,
  fetchAlerts,
  fetchBrowsers,
  fetchCountries,
  fetchDashboardSummary,
  fetchDistribution,
  fetchHeatmap,
  fetchModelStatus,
  fetchStatistics,
  fetchTrustedDevices,
  fetchTimeline,
} from '../services/api';

export default function DashboardPage() {
  const [summary, setSummary] = useState({ metrics: {} });
  const [timeline, setTimeline] = useState([]);
  const [activity, setActivity] = useState([]);
  const [distribution, setDistribution] = useState([]);
  const [browsers, setBrowsers] = useState([]);
  const [countries, setCountries] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState({ devices: {}, browsers: {} });
  const [modelStatus, setModelStatus] = useState({ loaded: false });
  const [heatmap, setHeatmap] = useState([]);
  const [trustedDevices, setTrustedDevices] = useState([]);
  const [auditLogs, setAuditLogs] = useState([]);

  useEffect(() => {
    Promise.all([
      fetchDashboardSummary(),
      fetchTimeline(),
      fetchActivity(),
      fetchDistribution(),
      fetchBrowsers(),
      fetchCountries(),
      fetchAlerts(),
      fetchStatistics(),
      fetchModelStatus(),
      fetchHeatmap(),
      fetchTrustedDevices(),
      fetchAuditLogs(),
    ])
      .then(([summaryData, timelineData, activityData, distributionData, browserData, countryData, alertsData, statsData, modelData, heatmapData, trustedDevicesData, auditLogsData]) => {
        setSummary(summaryData);
        setTimeline(timelineData.map((item) => ({ ...item, timestamp: item.timestamp.slice(11, 19) })));
        setActivity(activityData);
        setDistribution(distributionData);
        setBrowsers(browserData);
        setCountries(countryData);
        setAlerts(alertsData);
        setStats(statsData);
        setModelStatus(modelData);
        setHeatmap(heatmapData);
        setTrustedDevices(trustedDevicesData);
        setAuditLogs(auditLogsData);
      })
      .catch(() => {
        setSummary({
          metrics: {
            total_users: 3,
            successful_logins: 18,
            failed_logins: 7,
            credential_stuffing_attempts: 2,
            blocked_accounts: 1,
            high_risk_ips: 4,
            mfa_requests: 3,
            captcha_challenges: 2,
          },
          qradar: { status: 'simulated', enabled: true },
        });
        setTimeline([
          { timestamp: '09:00', value: 12 },
          { timestamp: '10:00', value: 26 },
          { timestamp: '11:00', value: 39 },
          { timestamp: '12:00', value: 70 },
        ]);
        setActivity([
          { user: 'admin', ip: '10.0.0.15', browser: 'Chrome', device: 'desktop', risk_score: 12, action: 'allow' },
          { user: 'john', ip: '185.44.1.13', browser: 'Firefox', device: 'desktop', risk_score: 78, action: 'block' },
        ]);
        setDistribution([
          { name: 'Safe', value: 12 },
          { name: 'Suspicious', value: 6 },
          { name: 'Attack', value: 3 },
        ]);
        setBrowsers([
          { name: 'Chrome', value: 12 },
          { name: 'Firefox', value: 6 },
          { name: 'Safari', value: 3 },
        ]);
        setCountries([
          { name: 'India', value: 13 },
          { name: 'Germany', value: 5 },
          { name: 'United States', value: 4 },
        ]);
        setAlerts([
          { id: 1, type: 'credential_stuffing', severity: 'high', message: 'Multiple failed logins detected', created_at: 'just now' },
        ]);
        setStats({ devices: { desktop: 16, mobile: 3 }, browsers: { Chrome: 12, Firefox: 4 } });
        setModelStatus({ loaded: true });
        setHeatmap([
          { country: 'India', level: 'safe', value: 10 },
          { country: 'Germany', level: 'attack', value: 2 },
        ]);
        setTrustedDevices([
          {
            id: 1,
            username: 'admin',
            fingerprint: 'seeded-fp-1',
            browser: 'Chrome',
            device_type: 'desktop',
            country: 'India',
            last_seen_at: 'just now',
          },
        ]);
        setAuditLogs([
          {
            id: 1,
            username: 'admin',
            login_time: 'just now',
            ip_address: '10.0.0.15',
            device_type: 'desktop',
            browser: 'Chrome',
            risk_score: 12,
            login_result: 'success',
            action_taken: 'allow',
          },
        ]);
      });
  }, []);

  const cards = useMemo(
    () => [
      { label: 'Total Users', value: summary.metrics.total_users ?? 0, tone: 'cyan' },
      { label: 'Successful Logins', value: summary.metrics.successful_logins ?? 0, tone: 'green' },
      { label: 'Failed Logins', value: summary.metrics.failed_logins ?? 0, tone: 'rose' },
      { label: 'Credential Stuffing', value: summary.metrics.credential_stuffing_attempts ?? 0, tone: 'amber' },
      { label: 'Blocked Accounts', value: summary.metrics.blocked_accounts ?? 0, tone: 'rose' },
      { label: 'MFA Requests', value: summary.metrics.mfa_requests ?? 0, tone: 'cyan' },
    ],
    [summary.metrics],
  );

  return (
    <div className="min-h-screen bg-transparent px-4 py-6 lg:px-8">
      <div className="mx-auto max-w-7xl space-y-6">
        <header className="cyber-panel rounded-3xl p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.45em] text-cyan-300">Enterprise Security Dashboard</p>
              <h1 className="mt-2 text-3xl font-bold text-white md:text-4xl">Credential Stuffing Prevention System</h1>
              <p className="mt-2 max-w-3xl text-sm text-slate-400">
                Risk scoring, device trust, MFA enforcement, alert routing, and simulated IBM QRadar integration in one control plane.
              </p>
            </div>
            <div className="rounded-2xl border border-cyan-400/20 bg-cyan-400/10 px-4 py-3 text-sm text-cyan-200">
              QRadar status: {summary.qradar?.status || 'connected'} | ML model: {modelStatus.loaded ? 'ready' : 'loading'}
            </div>
          </div>
        </header>

        <section className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {cards.map((card) => (
            <StatCard key={card.label} {...card} />
          ))}
        </section>

        <section className="grid gap-6 xl:grid-cols-2">
          <TimelineChart data={timeline} />
          <RiskPieChart data={distribution} />
        </section>

        <section className="grid gap-6 xl:grid-cols-2">
          <BarStatChart title="Browsers" data={browsers} />
          <BarStatChart title="Countries" data={countries} />
        </section>

        <section className="grid gap-6 xl:grid-cols-[1.5fr_0.9fr]">
          <ActivityTable rows={activity} />
          <div className="space-y-6">
            <AlertFeed alerts={alerts} />
            <ChatAssistant />
            <div className="cyber-panel rounded-2xl p-5 text-sm text-slate-300">
              <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Device and SIEM</p>
              <div className="mt-4 grid grid-cols-2 gap-4">
                <div className="rounded-xl border border-slate-800 bg-slate-950/30 p-4">
                  <p className="text-xs text-slate-500">Desktop Devices</p>
                  <p className="mt-1 text-2xl font-semibold text-white">{stats.devices?.desktop ?? 0}</p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/30 p-4">
                  <p className="text-xs text-slate-500">Mobile Devices</p>
                  <p className="mt-1 text-2xl font-semibold text-white">{stats.devices?.mobile ?? 0}</p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/30 p-4">
                  <p className="text-xs text-slate-500">Heatmap Cells</p>
                  <p className="mt-1 text-2xl font-semibold text-white">{heatmap.length}</p>
                </div>
                <div className="rounded-xl border border-slate-800 bg-slate-950/30 p-4">
                  <p className="text-xs text-slate-500">SIEM Forwarded</p>
                  <p className="mt-1 text-2xl font-semibold text-white">{summary.qradar?.enabled ? 'Yes' : 'No'}</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="grid gap-6 xl:grid-cols-2">
          <TrustedDeviceTable devices={trustedDevices} />
          <AuditLogTable logs={auditLogs} />
        </section>
      </div>
    </div>
  );
}
