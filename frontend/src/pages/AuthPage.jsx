import { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Notice } from '../components/Notice';

export default function AuthPage({ mode = 'login' }) {
  const isSignup = mode === 'signup'; const { login, register } = useAuth(); const navigate = useNavigate(); const location = useLocation();
  const [form, setForm] = useState({ username: '', email: '', password: '' }); const [error, setError] = useState(''); const [busy, setBusy] = useState(false);
  async function submit(event) {
    event.preventDefault(); setError(''); setBusy(true);
    try { if (isSignup) await register(form); else await login(form.username, form.password); navigate(location.state?.from || '/lobby'); }
    catch (err) { setError(Object.values(err.response?.data || {}).flat().join(' ') || 'We could not sign you in. Check your details and try again.'); }
    finally { setBusy(false); }
  }
  return <section className="auth-layout"><div className="auth-copy"><span className="eyebrow accent">THE ARENA IS OPEN</span><h1>One question.<br /><em>One opponent.</em><br />All to play for.</h1><p>Fast thinking wins. Pick your rival, trust your instincts, and climb the leaderboard.</p><div className="auth-stats"><div><b>01</b><span>Find a rival</span></div><div><b>10:00</b><span>Battle clock</span></div><div><b>3×</b><span>Wrong answers</span></div></div></div>
    <form className="auth-card" onSubmit={submit}><div className="auth-card-head"><span className="eyebrow">YOUR NEXT MATCH STARTS HERE</span><h2>{isSignup ? 'Create your account' : 'Welcome back'}</h2><p>{isSignup ? 'Make a name for yourself in the arena.' : 'Ready for another round?'}</p></div><Notice>{error}</Notice>
      <label className="field-label">Username<input className="input" required minLength="3" autoComplete="username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} placeholder="e.g. quizwhiz" /></label>
      {isSignup && <label className="field-label">Email address<input className="input" type="email" required autoComplete="email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" /></label>}
      <label className="field-label">Password<input className="input" type="password" required minLength={isSignup ? 8 : undefined} autoComplete={isSignup ? 'new-password' : 'current-password'} value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder={isSignup ? 'At least 8 characters' : 'Enter your password'} /></label>
      <button className="button button-primary button-full auth-submit" disabled={busy}>{busy ? 'One moment…' : isSignup ? 'Create account' : 'Sign in'} <span>→</span></button>
      <p className="auth-switch">{isSignup ? 'Already registered?' : 'New to the arena?'} <Link to={isSignup ? '/login' : '/signup'}>{isSignup ? 'Sign in' : 'Create an account'}</Link></p>
    </form></section>;
}
