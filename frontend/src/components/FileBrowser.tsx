import React, { useState } from 'react';
import { FileCode, FileText, Search, Folder } from 'lucide-react';

interface Props {
  files: string[];
  selectedFile: string | null;
  onSelectFile: (file: string) => void;
}

export const FileBrowser: React.FC<Props> = ({ files, selectedFile, onSelectFile }) => {
  const [filter, setFilter] = useState('');

  const filteredFiles = files.filter((f) =>
    f.toLowerCase().includes(filter.toLowerCase())
  );

  const getFileIcon = (fileName: string) => {
    if (fileName.endsWith('.py')) return <FileCode size={14} style={{ color: '#3572A5' }} />;
    if (fileName.endsWith('.ts') || fileName.endsWith('.tsx')) return <FileCode size={14} style={{ color: '#3178C6' }} />;
    if (fileName.endsWith('.js') || fileName.endsWith('.jsx')) return <FileCode size={14} style={{ color: '#F7DF1E' }} />;
    if (fileName.endsWith('.java')) return <FileCode size={14} style={{ color: '#b07219' }} />;
    return <FileText size={14} style={{ color: 'var(--text-secondary)' }} />;
  };

  return (
    <aside className="file-browser-panel">
      <div className="panel-header">
        <h3 className="panel-title"><Folder size={16} /> Repository Files</h3>
      </div>
      
      <div className="file-filter-wrapper">
        <Search size={14} className="filter-icon" />
        <input
          type="text"
          className="file-filter-input"
          placeholder="Filter files..."
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
        />
      </div>

      <div className="file-list">
        {filteredFiles.length === 0 ? (
          <p className="empty-msg">No files matched.</p>
        ) : (
          filteredFiles.map((file) => (
            <button
              key={file}
              className={`file-item ${selectedFile === file ? 'active' : ''}`}
              onClick={() => onSelectFile(file)}
            >
              {getFileIcon(file)}
              <span className="file-name" title={file}>{file}</span>
            </button>
          ))
        )}
      </div>
    </aside>
  );
};
