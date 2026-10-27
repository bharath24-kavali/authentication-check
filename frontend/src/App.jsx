import { Navigate, Route, Routes, useNavigate } from 'react-router-dom';
import DashboardPage from './pages/DashboardPage';
import LoginPage from './pages/LoginPage';
import { useEffect, useState } from 'react';

function Shell({ children }) {
  return <div className="min-h-screen bg-transparent">{children}</div>;
}

export default function App() {
  const [session, setSession] = useState(() => sessionStorage.getItem('csrfps-session'));
  const navigate = useNavigate();

  useEffect(() => {
    if (session) {
      navigate('/dashboard');
    }
  }, [session, navigate]);

  return (
    <Shell>
      <Routes>
        <Route path="/" element={<LoginPage onAuthenticated={(data) => { setSession(JSON.stringify(data)); sessionStorage.setItem('csrfps-session', JSON.stringify(data)); navigate('/dashboard'); }} />} />
        <Route path="/dashboard" element={session ? <DashboardPage /> : <Navigate to="/" replace />} />
      </Routes>
    </Shell>
  );
}
