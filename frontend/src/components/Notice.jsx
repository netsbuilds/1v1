export function Notice({ children, tone = 'error' }) {
  return children ? <div className={`notice notice-${tone}`} role="status">{children}</div> : null;
}

export function Spinner({ label = 'Loading' }) {
  return <div className="spinner-wrap"><span className="spinner" /><span>{label}</span></div>;
}
