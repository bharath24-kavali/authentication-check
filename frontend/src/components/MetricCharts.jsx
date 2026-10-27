import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

export function TimelineChart({ data }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Attack Timeline</p>
          <h3 className="text-lg font-semibold text-white">Risk over time</h3>
        </div>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="timelineFill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#22d3ee" stopOpacity={0.45} />
                <stop offset="95%" stopColor="#22d3ee" stopOpacity={0.02} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="#16324d" strokeDasharray="3 3" />
            <XAxis dataKey="timestamp" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <Tooltip contentStyle={{ background: '#0b1424', border: '1px solid #17304d' }} />
            <Area type="monotone" dataKey="value" stroke="#22d3ee" fill="url(#timelineFill)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function RiskPieChart({ data }) {
  const colors = ['#22d3ee', '#10b981', '#f59e0b'];

  return (
    <div className="cyber-panel rounded-2xl p-5">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Risk Distribution</p>
      <h3 className="mb-4 text-lg font-semibold text-white">Session state</h3>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie data={data} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={92} label>
              {data.map((entry, index) => (
                <Cell key={entry.name} fill={colors[index % colors.length]} />
              ))}
            </Pie>
            <Tooltip contentStyle={{ background: '#0b1424', border: '1px solid #17304d' }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}

export function BarStatChart({ title, data, dataKey = 'value' }) {
  return (
    <div className="cyber-panel rounded-2xl p-5">
      <p className="text-xs uppercase tracking-[0.3em] text-slate-400">{title}</p>
      <h3 className="mb-4 text-lg font-semibold text-white">Live breakdown</h3>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid stroke="#16324d" strokeDasharray="3 3" />
            <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <YAxis tick={{ fill: '#94a3b8', fontSize: 12 }} />
            <Tooltip contentStyle={{ background: '#0b1424', border: '1px solid #17304d' }} />
            <Bar dataKey={dataKey} fill="#10b981" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
