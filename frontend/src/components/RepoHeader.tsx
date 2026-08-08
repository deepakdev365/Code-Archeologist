import React, { useState } from 'react';
import { RepoInfo } from '../types';
import { GitBranch, Folder, Github, Search, Play, RefreshCw } from 'lucide-react';

interface Props {
  repoInfo: RepoInfo | null;
  onLoadRepo: (pathOrUrl: string) => void;
  loading: boolean;
}

export const RepoHeader: React.FC<Props> = ({ repoInfo, onLoadRepo, loading }) => {
  const [inputVal, setInputVal] = useState(repoInfo?.repo_path || '.');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputVal.trim()) {
      onLoadRepo(inputVal.trim());
    }
  };

  return (
    <header className="repo-header">
      <div className="header-brand">
        <span className="brand-logo">🏛️</span>
        <div>
          <h1 className="brand-title">CODE ARCHAEOLOGIST</h1>
          <p className="brand-tagline">"Understand why the code exists before you change it."</p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="repo-form">
        <div className="input-wrapper">
          <Search size={16} className="search-icon" />
          <input
            type="text"
            className="repo-input"
            placeholder="Local folder path or GitHub URL (e.g. https://github.com/user/repo)"
            value={inputVal}
            onChange={(e) => setInputVal(e.target.value)}
          />
        </div>
        <button type="submit" className="load-btn" disabled={loading}>
          {loading ? <RefreshCw className="spin" size={16} /> : <Play size={16} />}
          {loading ? 'Analyzing...' : 'Load Repo'}
        </button>
      </form>

      {repoInfo && (
        <div className="repo-meta-bar">
          <span className="meta-item">
            {repoInfo.is_github ? <Github size={14} /> : <Folder size={14} />}
            <strong>{repoInfo.repo_name}</strong>
          </span>
          <span className="meta-item">
            <GitBranch size={14} />
            {repoInfo.current_branch}
          </span>
          <span className="meta-badge">
            {repoInfo.commit_count} Commits
          </span>
          <span className="meta-badge">
            {repoInfo.files.length} Files
          </span>
        </div>
      )}
    </header>
  );
};
