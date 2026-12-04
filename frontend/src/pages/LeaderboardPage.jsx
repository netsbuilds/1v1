import { useEffect, useState } from 'react';
import api from '../services/api';
import { Spinner } from '../components/Notice';

export default function LeaderboardPage() {
  const [players, setPlayers] = useState(null);
  useEffect(() => { api.get('/leaderboard/').then(({ data }) => setPlayers(data)).catch(() => setPlayers([])); }, []);
  return <><section className="page-heading"><div><span className="eyebrow accent">THE ARENA'S BEST</span><h1>Leaderboard<span className="heading-period">.</span></h1><p>Every win moves you one place closer to the top.</p></div><div className="leaderboard-icon">♛</div></section><section className="panel leaderboard-panel"><div className="leaderboard-row leaderboard-header"><span>RANK / PLAYER</span><span>BATTLES</span><span>WINS</span><span>WIN RATE</span></div>{players === null ? <Spinner /> : players.length ? players.map((p, i) => <div className={`leaderboard-row ${i === 0 ? 'leader-first' : ''}`} key={p.username}><span className="rank-player"><b className="rank-number">{String(i + 1).padStart(2, '0')}</b><span className="rank-avatar">{p.username.slice(0, 1).toUpperCase()}</span><strong>{p.username}</strong>{i === 0 && <span className="crown">♛</span>}</span><span>{p.played}</span><strong>{p.wins}</strong><span>{p.played ? `${Math.round(p.wins / p.played * 100)}%` : '—'}</span></div>) : <div className="empty-state"><h3>The board is still open.</h3><p>Win your first battle to claim a place here.</p></div>}</section></>;
}
