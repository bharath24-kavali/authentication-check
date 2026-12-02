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
  const [loadError, setLoadError] = useState('');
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
      .then(() => setLoadError(''))
      .catch(() => {
        setLoadError('Unable to load dashboard data from the backend. Check that the API is running, then refresh this page.');
        setSummary({ metrics: {}, qradar: { status: 'unavailable', enabled: false } });
        setTimeline([]);
        setActivity([]);
        setDistribution([]);
        setBrowsers([]);
        setCountries([]);
        setAlerts([]);
        setStats({ devices: {}, browsers: {} });
        setModelStatus({ loaded: false });
        setHeatmap([]);
        setTrustedDevices([]);
        setAuditLogs([]);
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

        {loadError && (
          <div role="alert" className="rounded-xl border border-rose-400/30 bg-rose-400/10 px-4 py-3 text-sm text-rose-200">
            {loadError}
          </div>
        )}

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
