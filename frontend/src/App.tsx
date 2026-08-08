import React, { useState, useEffect } from 'react';

export default function App() {
  const [health, setHealth] = useState<{ status?: string; service?: string; version?: string } | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('/api/health')
      .then((res) => res.json())
      .then((data) => {
        setHealth(data);
        setLoading(false);
      })
      .catch(() => {
        setHealth({ status: 'offline' });
        setLoading(false);
      });
  }, []);

  return (
    <div style={{ padding: '24px', maxWidth: '1200px', margin: '0 auto' }}>
      <header style={{ borderBottom: '1px solid var(--border-color)', paddingBottom: '16px', marginBottom: '24px' }}>
        <h1 style={{ fontSize: '24px', fontWeight: 700, color: 'var(--text-bright)', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <span>🏛️</span> Code Archeologist
        </h1>
        <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
          "Understand why the code exists before you change it."
        </p>
      </header>

      <main>
        <div style={{ background: 'var(--bg-secondary)', border: '1px solid var(--border-color)', borderRadius: '6px', padding: '20px' }}>
          <h2 style={{ fontSize: '16px', color: 'var(--text-bright)', marginBottom: '12px' }}>Backend API Connection</h2>
          {loading ? (
            <p style={{ color: 'var(--text-secondary)' }}>Connecting to FastAPI backend...</p>
          ) : (
            <div>
              <p style={{ color: health?.status === 'healthy' ? 'var(--accent-green)' : 'var(--accent-red)', fontWeight: 600 }}>
                Status: {health?.status || 'Unknown'}
              </p>
              {health?.service && (
                <p style={{ color: 'var(--text-secondary)', marginTop: '4px' }}>
                  {health.service} (v{health.version})
                </p>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
