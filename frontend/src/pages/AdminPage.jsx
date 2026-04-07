import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import API from '../api/axios';
import './AdminPage.css';

export default function AdminPage() {
  const { user, logout } = useAuth();

  // Stats
  const [stats, setStats] = useState(null);
  const [statsLoading, setStatsLoading] = useState(true);
  const [statsError, setStatsError] = useState('');

  // Recrawl
  const [url, setUrl] = useState('');
  const [maxPages, setMaxPages] = useState(10);
  const [crawlLoading, setCrawlLoading] = useState(false);
  const [crawlResult, setCrawlResult] = useState(null);
  const [crawlError, setCrawlError] = useState('');

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    setStatsLoading(true);
    setStatsError('');
    try {
      const res = await API.get('/admin/stats');
      setStats(res.data);
    } catch (err) {
      setStatsError(err.response?.data?.detail || 'Failed to load stats.');
    } finally {
      setStatsLoading(false);
    }
  };

  const handleRecrawl = async (e) => {
    e.preventDefault();
    setCrawlLoading(true);
    setCrawlError('');
    setCrawlResult(null);
    try {
      const res = await API.post('/admin/recrawl', {
        url,
        max_pages: maxPages,
      });
      setCrawlResult(res.data);
      fetchStats(); // refresh stats
    } catch (err) {
      setCrawlError(err.response?.data?.detail || 'Recrawl failed.');
    } finally {
      setCrawlLoading(false);
    }
  };

  return (
    <div className="admin-page">
      {/* ─── Header ─── */}
      <header className="header glass-card">
        <div className="header-inner">
          <h1 className="header-logo">⚡ IntelliSearch</h1>
          <div className="header-right">
            <Link to="/search" className="btn btn-secondary btn-sm" id="back-search">
              ← Search
            </Link>
            <span className="header-user">{user?.username}</span>
            <button className="btn btn-danger btn-sm" onClick={logout} id="admin-logout-btn">
              Logout
            </button>
          </div>
        </div>
      </header>

      <main className="admin-main container">
        <h2 className="admin-title fade-in">Admin Dashboard</h2>

        {/* ─── Stats ─── */}
        <section className="admin-section fade-in">
          <h3 className="section-title">System Stats</h3>

          {statsLoading && (
            <div className="loading-center"><div className="spinner spinner-lg" /></div>
          )}
          {statsError && <div className="alert alert-error">{statsError}</div>}

          {stats && (
            <div className="stats-grid">
              <div className="stat-card glass-card">
                <span className="stat-value">{stats.total_documents}</span>
                <span className="stat-label">Documents</span>
              </div>
              <div className="stat-card glass-card">
                <span className="stat-value">{stats.total_users}</span>
                <span className="stat-label">Users</span>
              </div>
              <div className="stat-card glass-card">
                <span className="stat-value stat-value-sm">{stats.collection_name}</span>
                <span className="stat-label">Collection</span>
              </div>
            </div>
          )}
        </section>

        {/* ─── Recrawl ─── */}
        <section className="admin-section fade-in" style={{ animationDelay: '0.1s' }}>
          <h3 className="section-title">Recrawl Website</h3>

          <form className="recrawl-form glass-card" onSubmit={handleRecrawl}>
            <div className="form-group">
              <label className="form-label" htmlFor="crawl-url">Website URL</label>
              <input
                id="crawl-url"
                className="form-input"
                type="url"
                placeholder="https://example.com"
                value={url}
                onChange={(e) => setUrl(e.target.value)}
                required
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="crawl-max">Max Pages</label>
              <input
                id="crawl-max"
                className="form-input"
                type="number"
                min={1}
                max={100}
                value={maxPages}
                onChange={(e) => setMaxPages(Math.min(100, Math.max(1, Number(e.target.value))))}
              />
            </div>

            <button
              id="recrawl-submit"
              className="btn btn-primary"
              type="submit"
              disabled={crawlLoading}
            >
              {crawlLoading ? <><div className="spinner" /> Crawling…</> : 'Start Recrawl'}
            </button>
          </form>

          {crawlError && <div className="alert alert-error" style={{ marginTop: '1rem' }}>{crawlError}</div>}

          {crawlResult && (
            <div className="alert alert-success" style={{ marginTop: '1rem' }}>
              ✅ Crawled <strong>{crawlResult.pages_crawled}</strong> pages
              &nbsp;·&nbsp;Stored <strong>{crawlResult.total_chunks}</strong> chunks
              &nbsp;·&nbsp;Collection: {crawlResult.collection_name}
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
