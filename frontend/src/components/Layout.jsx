import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Layout() {
  const { user, logout } = useAuth(); const navigate = useNavigate();
  function signOut() { logout(); navigate('/login'); }
  return <div className="app-shell">
    <header className="topbar"><NavLink className="brand" to="/"><span className="brand-mark">1v</span><span>ONEVONE<span className="brand-dot">.</span></span></NavLink>
      <nav className="nav-links"><NavLink to="/lobby">Battle lobby</NavLink>{user && <NavLink to="/questions">Question bank</NavLink>}<NavLink to="/leaderboard">Leaderboard</NavLink></nav>
      <div className="account-area">{user ? <><span className="avatar">{user.username.slice(0, 1).toUpperCase()}</span><span className="account-name">{user.username}</span><button className="button button-quiet button-small" onClick={signOut}>Sign out</button></> : <NavLink className="button button-outline button-small" to="/login">Sign in</NavLink>}</div>
    </header>
    <main className="page"><Outlet /></main>
    <footer className="footer"><span>ONEVONE <i>·</i> Quick minds, head to head.</span><span>Built for the next big brain.</span></footer>
  </div>;
}
