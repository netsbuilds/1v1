export default function BattleCard({ battle, user, onJoin, onOpen, onAccept, pending = false }) {
  const owner = battle.owner === user?.id;
  const myRequest = battle.requests?.some((item) => item.user === user?.id);
  return <article className="battle-card">
    <div className="battle-card-top"><span className={`status-pill status-${battle.status}`}>{battle.status}</span><span className="battle-id">DUEL #{String(battle.id).padStart(4, '0')}</span></div>
    <div className="battle-host"><span className="host-avatar">{battle.owner_name?.slice(0, 1).toUpperCase()}</span><div><span className="eyebrow">HOSTED BY</span><strong>{battle.owner_name}</strong></div></div>
    <div className="battle-meta"><span>⚡ 1v1 quick match</span><span>◷ 10 min</span><span>✕ 3 strikes</span></div>
    <div className="battle-card-actions">{battle.status === 'waiting' && owner && <><span className="request-count">{battle.requests?.length || 0} join requests</span>{battle.requests?.map((r) => <button key={r.id} className="button button-primary button-small" onClick={() => onAccept(battle.id, r.id)}>Accept {r.username}</button>)}</>}
      {battle.status === 'waiting' && !owner && <button className="button button-primary button-full" disabled={myRequest || pending} onClick={() => onJoin(battle.id)}>{pending ? 'Sending…' : myRequest ? 'Request sent' : 'Request to join'} <span>→</span></button>}
      {battle.status !== 'waiting' && <button className="button button-outline button-full" onClick={() => onOpen(battle.id)}>{battle.status === 'active' ? 'Enter battle' : 'View results'} <span>→</span></button>}
    </div>
  </article>;
}
