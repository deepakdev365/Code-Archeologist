import React from 'react';
import { CodeElement } from '../types';
import { Code, Compass, Search } from 'lucide-react';

interface Props {
  filePath: string | null;
  content: string;
  elements: CodeElement[];
  selectedElement: string | null;
  onSelectElement: (name: string | null) => void;
  onInvestigate: () => void;
  loadingAnalysis: boolean;
}

export const CodeViewer: React.FC<Props> = ({
  filePath,
  content,
  elements,
  selectedElement,
  onSelectElement,
  onInvestigate,
  loadingAnalysis
}) => {
  if (!filePath) {
    return (
      <div className="code-viewer-panel empty-state">
        <Compass size={48} className="empty-icon" />
        <h3>No File Selected</h3>
        <p>Select a file from the repository browser on the left to begin code investigation.</p>
      </div>
    );
  }

  const lines = content.split('\n');
  const activeElem = elements.find((e) => e.name === selectedElement);

  return (
    <div className="code-viewer-panel">
      <div className="code-header">
        <div className="code-title-wrapper">
          <Code size={16} />
          <span className="code-filepath">{filePath}</span>
        </div>

        <div className="code-actions">
          <select
            className="element-selector"
            value={selectedElement || ''}
            onChange={(e) => onSelectElement(e.target.value || null)}
          >
            <option value="">-- Whole File --</option>
            {elements.map((elem) => (
              <option key={`${elem.element_type}-${elem.name}`} value={elem.name}>
                {elem.element_type.toUpperCase()}: {elem.name} (L{elem.line_start}-L{elem.line_end})
              </option>
            ))}
          </select>

          <button
            className="investigate-btn"
            onClick={onInvestigate}
            disabled={loadingAnalysis}
          >
            <Search size={14} />
            {loadingAnalysis ? 'Investigating...' : 'Investigate Code'}
          </button>
        </div>
      </div>

      <div className="code-container">
        <pre className="code-pre">
          {lines.map((line, idx) => {
            const lineNum = idx + 1;
            const isHighlighted =
              activeElem &&
              lineNum >= activeElem.line_start &&
              lineNum <= activeElem.line_end;

            return (
              <div
                key={lineNum}
                className={`code-line ${isHighlighted ? 'highlighted' : ''}`}
              >
                <span className="line-num">{lineNum}</span>
                <span className="line-text">{line}</span>
              </div>
            );
          })}
        </pre>
      </div>
    </div>
  );
};
