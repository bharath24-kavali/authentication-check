import { ShieldCheck, LockKeyhole, UserRound, RefreshCw } from 'lucide-react';
import { useState, useEffect, useCallback, useRef } from 'react';
import { submitLogin, verifyMfa, generateCaptcha } from '../services/api';

const initialForm = {
  username: 'admin',
  password: 'Admin@12345',
  ip_address: '10.0.0.15',
  browser: 'Chrome',
  operating_system: 'Windows',
  device_type: 'desktop',
  country: 'India',
  timezone: 'UTC+05:30',
  user_agent: 'Mozilla/5.0 Chrome',
  screen_resolution: '1920x1080',
  language: 'en-US',
  canvas_fingerprint: 'seeded-canvas',
  cookies_enabled: true,
};

export default function LoginPage({ onAuthenticated }) {
  const [form, setForm] = useState(initialForm);
  const [status, setStatus] = useState('Ready for secure login');
  const [challenge, setChallenge] = useState(null);
  const [otp, setOtp] = useState('');

  // CAPTCHA state
  const [captchaId, setCaptchaId] = useState('');
  const [captchaSvg, setCaptchaSvg] = useState('');
  const [captchaAnswer, setCaptchaAnswer] = useState('');
  const [captchaLoading, setCaptchaLoading] = useState(false);
  const captchaRequestRef = useRef(0);

  const loadCaptcha = useCallback(async () => {
    const requestId = captchaRequestRef.current + 1;
    captchaRequestRef.current = requestId;
    setCaptchaLoading(true);
    setCaptchaId('');
    setCaptchaAnswer('');
    setCaptchaSvg('');

    for (let attempt = 0; attempt < 3; attempt += 1) {
      try {
        const data = await generateCaptcha();
        if (requestId !== captchaRequestRef.current) {
          return;
        }
        setCaptchaId(data.challenge_id);
        setCaptchaSvg(data.captcha_image);
        setCaptchaLoading(false);
        return;
      } catch (error) {
        if (requestId !== captchaRequestRef.current) {
          return;
        }
        if (attempt === 2) {
          setStatus('CAPTCHA unavailable. Check that the backend is running and refresh to retry.');
        } else {
          await new Promise((resolve) => setTimeout(resolve, 500));
        }
      }
    }
    setCaptchaLoading(false);
  }, []);

  useEffect(() => {
    loadCaptcha();
  }, [loadCaptcha]);

  async function handleSubmit(event) {
    event.preventDefault();

    if (!captchaId || !captchaAnswer.trim()) {
      setStatus('Please solve the CAPTCHA before continuing.');
      return;
    }

    setStatus('Evaluating risk engine...');
    try {
      const data = await submitLogin({
        ...form,
        captcha_id: captchaId,
        captcha_answer: captchaAnswer,
      });
      const factors = data.risk_factors?.length ? ` Factors: ${data.risk_factors.join(', ')}.` : '';
      if (data.requires_mfa) {
        setChallenge('mfa');
        setOtp(data.challenge_code || '');
        setStatus(
          data.challenge_code
            ? `Risk ${data.risk_score} (${data.risk_level}). MFA required. Use simulated code ${data.challenge_code}.${factors}`
            : `Risk ${data.risk_score} (${data.risk_level}). MFA required.${factors}`,
        );
        return;
      }
      setStatus(`Login granted. Risk ${data.risk_score} (${data.risk_level}).${factors}`);
      onAuthenticated(data);
    } catch (error) {
      const detail = error?.response?.data?.detail || 'Login blocked by the security engine';
      setStatus(detail);
      // Refresh CAPTCHA on failure so user must solve a new one
      loadCaptcha();
    }
  }

  async function handleVerifyMfa(event) {
    event.preventDefault();
    try {
      const data = await verifyMfa({ username: form.username, otp });
      setStatus('MFA verified. Access granted.');
      setChallenge(null);
      onAuthenticated({ access_token: data.next_step, username: form.username });
    } catch (error) {
      setStatus(error?.response?.data?.detail || 'Invalid OTP');
    }
  }

  return (
    <div className="grid min-h-screen lg:grid-cols-[1.1fr_0.9fr]">
      <div className="relative overflow-hidden px-6 py-10 lg:px-12">
        <div className="absolute inset-0 cyber-grid opacity-30" />
        <div className="absolute left-10 top-10 h-44 w-44 rounded-full bg-cyan-400/20 blur-3xl" />
        <div className="absolute right-10 top-24 h-44 w-44 rounded-full bg-emerald-400/10 blur-3xl" />
        <div className="relative z-10 flex h-full flex-col justify-between">
          <div>
            <p className="text-xs uppercase tracking-[0.45em] text-cyan-300">Enterprise Login Defense</p>
            <h1 className="mt-4 max-w-2xl text-4xl font-bold leading-tight text-white md:text-6xl">
              Credential Stuffing Prevention System
            </h1>
            <p className="mt-5 max-w-2xl text-lg text-slate-300">
              Detect credential stuffing with device fingerprinting, IP reputation analysis, ML risk scoring, CAPTCHA, and MFA.
            </p>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="cyber-panel rounded-2xl p-4">
              <ShieldCheck className="text-cyan-300" />
              <p className="mt-3 text-sm text-slate-300">Adaptive risk engine</p>
            </div>
            <div className="cyber-panel rounded-2xl p-4">
              <LockKeyhole className="text-emerald-300" />
              <p className="mt-3 text-sm text-slate-300">MFA and CAPTCHA orchestration</p>
            </div>
            <div className="cyber-panel rounded-2xl p-4">
              <UserRound className="text-amber-300" />
              <p className="mt-3 text-sm text-slate-300">Device trust and audit logs</p>
            </div>
          </div>
        </div>
      </div>
      <div className="flex items-center justify-center px-6 py-10">
        <div className="cyber-panel w-full max-w-xl rounded-3xl p-8">
          <p className="text-xs uppercase tracking-[0.3em] text-slate-400">Secure Access</p>
          <h2 className="mt-3 text-2xl font-semibold text-white">Authenticate to the security console</h2>
          <p className="mt-2 text-sm text-slate-400">Use the sample credentials or register a new user through the API.</p>
          <form className="mt-6 space-y-4" onSubmit={handleSubmit}>
            {Object.entries(form).map(([key, value]) => (
              key === 'cookies_enabled' ? (
                <label key={key} className="flex items-center gap-3 text-sm text-slate-300">
                  <input
                    type="checkbox"
                    checked={form.cookies_enabled}
                    onChange={(event) => setForm({ ...form, cookies_enabled: event.target.checked })}
                  />
                  Cookies enabled
                </label>
              ) : (
                <input
                  key={key}
                  value={value}
                  onChange={(event) => setForm({ ...form, [key]: event.target.value })}
                  className="w-full rounded-xl border border-slate-800 bg-slate-950/60 px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-cyan-400/60"
                  placeholder={key.replaceAll('_', ' ')}
                />
              )
            ))}

            {/* CAPTCHA Widget */}
            <div className="rounded-2xl border border-slate-700/60 bg-slate-900/50 p-4">
              <div className="flex items-center justify-between mb-3">
                <p className="text-xs uppercase tracking-[0.2em] text-cyan-300 font-semibold">
                  🛡️ Security Verification
                </p>
                <button
                  type="button"
                  onClick={loadCaptcha}
                  disabled={captchaLoading}
                  className="flex items-center gap-1.5 rounded-lg border border-slate-700 bg-slate-800/50 px-3 py-1.5 text-xs text-slate-300 transition hover:border-cyan-400/40 hover:text-cyan-300 disabled:opacity-50"
                  title="Load new CAPTCHA"
                >
                  <RefreshCw className={`h-3.5 w-3.5 ${captchaLoading ? 'animate-spin' : ''}`} />
                  Refresh
                </button>
              </div>
              <div className="flex justify-center mb-3">
                {captchaSvg ? (
                  <div
                    className="rounded-xl border border-slate-700/40 overflow-hidden"
                    dangerouslySetInnerHTML={{ __html: captchaSvg }}
                  />
                ) : (
                  <div className="flex items-center justify-center h-[70px] w-[220px] rounded-xl border border-slate-700/40 bg-slate-950">
                    <span className="text-xs text-slate-500">Loading CAPTCHA...</span>
                  </div>
                )}
              </div>
              <p className="text-xs text-slate-500 mb-2">Solve the math problem shown above</p>
              <input
                value={captchaAnswer}
                onChange={(e) => setCaptchaAnswer(e.target.value)}
                className="w-full rounded-xl border border-slate-800 bg-slate-950/60 px-4 py-3 text-sm text-white outline-none placeholder:text-slate-500 focus:border-cyan-400/60"
                placeholder="Enter your answer"
                autoComplete="off"
              />
            </div>

            <button
              disabled={captchaLoading || !captchaId || !captchaAnswer.trim()}
              className="w-full rounded-xl bg-cyan-400 px-4 py-3 font-semibold text-slate-950 transition hover:bg-cyan-300 disabled:cursor-not-allowed disabled:opacity-50"
            >
              Run secure login
            </button>
          </form>
          {challenge === 'mfa' && (
            <form className="mt-6 flex gap-3" onSubmit={handleVerifyMfa}>
              <input
                value={otp}
                onChange={(event) => setOtp(event.target.value)}
                className="w-full rounded-xl border border-slate-800 bg-slate-950/60 px-4 py-3 text-sm text-white outline-none focus:border-cyan-400/60"
                placeholder="Enter 6-digit OTP"
              />
              <button className="rounded-xl border border-emerald-400/30 bg-emerald-400/10 px-4 py-3 text-sm font-semibold text-emerald-200">
                Verify OTP
              </button>
            </form>
          )}
          <div className="mt-6 rounded-2xl border border-slate-800 bg-slate-950/40 p-4 text-sm text-slate-300">
            {status}
          </div>
        </div>
      </div>
    </div>
  );
}
