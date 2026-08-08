import React from 'react';
import { TimelineItem } from '../types';
import { Clock, GitCommit, User } from 'lucide-react';

interface Props {
  timeline: TimelineItem[];
}

export const TimelineView: React.FC<Props> = ({ timeline }) => {
  if (!timeline || timeline.length === 0) {
    return (
      <div className="timeline-empty">
        <Clock size={16} /> No commit timeline events recorded.
      </div>
    );
  }

  return (
    <div className="timeline-section">
      <h3 className="section-title">
        <Clock size={16} /> Historical Commit Timeline
      </h3>
      <div className="timeline-container">
        {timeline.map((item, index) => (
          <div key={`${item.commit_hash}-${index}`} className="timeline-item">
            <div className="timeline-marker">
              <GitCommit size={14} />
            </div>
            <div className="timeline-content">
              <div className="timeline-header">
                <span className="timeline-date">{item.date}</span>
                <span className="commit-badge" title={item.commit_hash}>
                  {item.short_hash}
                </span>
                <span className="author-tag">
                  <User size={12} /> {item.author}
                </span>
              </div>
              <p className="timeline-desc">{item.event_description}</p>
              {item.impact && <span className="impact-note">{item.impact}</span>}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
