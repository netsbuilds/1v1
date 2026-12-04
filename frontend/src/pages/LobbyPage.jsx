import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../services/api';
import { getPusher } from '../services/realtime';
import { useAuth } from '../context/AuthContext';
import BattleCard from '../components/BattleCard';
import { Notice, Spinner } from '../components/Notice';

export default function LobbyPage() {
  const { user } = useAuth(); const navigate = useNavigate(); const [battles, setBattles] = useState([]); const [loading, setLoading] = useState(true); const [busy, setBusy] = useState(false); const [error, setError] = useState('');
  const load = useCallback(async () => { try { const { data } = await api.get('/battles/'); setBattles(data); setError(''); } catch { setError('Could not load the lobby. Check that the API is running.'); } finally { setLoading(false); } }, []);
  useEffect(() => { load(); const timer = setInterval(load, 5000); const pusher = getPusher(); const channel = pusher?.subscribe('lobby'); const personal = user ? pusher?.subscribe(`private-user-${user.id}`) : null; channel?.bind('battle-created', load); personal?.bind('join-request', load); personal?.bind('battle-started', load); return () => { clearInterval(timer); channel?.unbind_all(); personal?.unbind_all(); pusher?.unsubscribe('lobby'); if (user) pusher?.unsubscribe(`private-user-${user.id}`); }; }, [load, user?.id]);
  async function createBattle() { setBusy(true); setError(''); try { const { data } = await api.post('/battles/'); await load(); navigate(`/battle/${data.id}`); } catch (e) { setError(Object.values(e.response?.data || {}).flat().join(' ') || 'Could not create your battle.'); } finally { setBusy(false); } }
  async function join(id) { setBusy(true); setError(''); try { await api.post(`/battles/${id}/request_join/`); await load(); } catch (e) { setError(Object.values(e.response?.data || {}).flat().join(' ') || 'Could not send join request.'); } finally { setBusy(false); } }
  async function accept(id, requestId) { setBusy(true); setError(''); try { await api.post(`/battles/${id}/accept/${requestId}/`); navigate(`/battle/${id}`); } catch (e) { setError(Object.values(e.response?.data || {}).flat().join(' ') || 'Could not start battle. Add at least five MCQs first.'); } finally { setBusy(false); } }
  return <><section className="page-heading lobby-heading"><div><span className="eyebrow accent">LIVE MATCHMAKING</span><h1>Battle lobby<span className="heading-period">.</span></h1><p>Find an open challenge or start one of your own.</p></div>{user && <button className="button button-primary" onClick={createBattle} disabled={busy}>＋ Create a battle</button>}</section>
    <div className="lobby-banner"><div className="live-indicator"><span /> LIVE</div><div><strong>Step into the arena.</strong><span>Challenge a player and prove your knowledge, one question at a time.</span></div><div className="banner-rules"><span><b>10</b> MINUTES</span><span><b>3</b> STRIKES</span></div></div>
    <Notice>{error}</Notice>
    <section className="section-block"><div className="section-heading"><div><span className="eyebrow">THE MATCHMAKING BOARD</span><h2>Open challenges <span className="count-badge">{battles.filter((b) => b.status === 'waiting').length}</span></h2></div><button className="text-button" onClick={load}>↻ Refresh</button></div>
      {loading ? <Spinner label="Finding open battles" /> : battles.length ? <div className="battle-grid">{battles.map((battle) => <BattleCard key={battle.id} battle={battle} user={user} pending={busy} onJoin={join} onAccept={accept} onOpen={(id) => navigate(`/battle/${id}`)} />)}</div> : <div className="empty-state"><div className="empty-icon">⌁</div><h3>No challenges just yet</h3><p>Be the first in the arena. Create a battle and invite someone to join.</p>{user && <button className="button button-outline" onClick={createBattle} disabled={busy}>Create the first battle <span>→</span></button>}</div>}</section>
  </>;
}
