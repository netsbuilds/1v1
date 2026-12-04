import { createContext, useContext, useEffect, useState } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    if (!localStorage.getItem('access')) { setReady(true); return; }
    api.get('/auth/me/').then(({ data }) => setUser(data)).catch(() => setUser(null)).finally(() => setReady(true));
  }, []);
  async function login(username, password) {
    const { data } = await api.post('/auth/login/', { username, password });
    localStorage.setItem('access', data.access); localStorage.setItem('refresh', data.refresh);
    const profile = await api.get('/auth/me/'); setUser(profile.data); return profile.data;
  }
  async function register(values) {
    await api.post('/auth/register/', values); return login(values.username, values.password);
  }
  function logout() { localStorage.removeItem('access'); localStorage.removeItem('refresh'); setUser(null); }
  return <AuthContext.Provider value={{ user, ready, login, register, logout }}>{children}</AuthContext.Provider>;
}
export const useAuth = () => useContext(AuthContext);
