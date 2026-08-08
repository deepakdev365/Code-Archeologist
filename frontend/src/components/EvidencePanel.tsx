import React from 'react';
import { ArchaeologyReport } from '../types';
import { TimelineView } from './TimelineView';
import { ShieldCheck, HelpCircle, FileText, CheckCircle2, AlertCircle, Link } from 'lucide-react';

interface Props {
  report: ArchaeologyReport | null;
  loading: boolean;
}

export const EvidencePanel: React.FC<Props> = ({ report, loading }) => {
  if (loading) {
    return (
      <div className="evidence-panel loading-state">
        <div className="loader-spinner"></div>
        <h4>Synthesizing Grounded Code Archaeology Report...</h4>
        <p className="loading-sub">Analyzing Git blame, AST definitions, call usages, and unit tests.</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="evidence-panel empty-state">
        <ShieldCheck size={36} className="empty-icon" />
        <h4>Archaeology Analysis Ready</h4>
        <p>Select a file/function and click <strong>"Investigate Code"</strong> to generate an evidence-grounded report.</p>
      </div>
    );
  }

  const getConfidenceClass = (confidence: string) => {
    switch (confidence) {
      case 'High': return 'conf-high';
      case 'Medium': return 'conf-med';
      case 'Low': return 'conf-low';
      case 'Insufficient Evidence': return 'conf-insufficient';
      default: return 'conf-med';
    }
  };

  return (
    <div className="evidence-panel">
      {/* Header Summary */}
      <div className="report-header">
        <div className="header-top">
          <span className="target-pill">
            {report.element_type.toUpperCase()}: <strong>{report.target_element}</strong>
          </span>
          <span className={`confidence-badge ${getConfidenceClass(report.confidence)}`}>
            <ShieldCheck size={14} /> Confidence: {report.confidence}
          </span>
        </div>

        <h2 className="report-title">{report.summary}</h2>

        <div className="purpose-box">
          <h4 className="box-title">PURPOSE & REASON FOR IMPLEMENTATION</h4>
          <p className="purpose-text">{report.purpose}</p>
        </div>
      </div>

      {report.insufficient_evidence_reason && (
        <div className="insufficient-alert">
          <AlertCircle size={16} />
          <span><strong>Insufficient Evidence:</strong> {report.insufficient_evidence_reason}</span>
        </div>
      )}

      {/* Historical Timeline (Phase 10) */}
      <TimelineView timeline={report.timeline} />

      {/* FACTS PANEL */}
      <div className="evidence-section facts-section">
        <h3 className="section-title facts-title">
          <CheckCircle2 size={16} /> FACTS (DIRECTLY VERIFIED FROM REPOSITORY)
        </h3>
        {report.facts.length === 0 ? (
          <p className="empty-section">No direct facts verified.</p>
        ) : (
          <div className="facts-grid">
            {report.facts.map((fact) => (
              <div key={fact.id} className="fact-card">
                <div className="fact-header">
                  <span className="fact-id">{fact.id}</span>
                  <span className="fact-cat">{fact.category}</span>
                  <span className="fact-source">Source: {fact.source}</span>
                </div>
                <p className="fact-desc">{fact.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* INFERENCES PANEL */}
      <div className="evidence-section inferences-section">
        <h3 className="section-title inferences-title">
          <Link size={16} /> REASONABLE INFERENCES
        </h3>
        {report.inferences.length === 0 ? (
          <p className="empty-section">No inferences derived.</p>
        ) : (
          <div className="inferences-list">
            {report.inferences.map((inf) => (
              <div key={inf.id} className="inference-card">
                <div className="inf-header">
                  <span className="inf-id">{inf.id}</span>
                  <span className="inf-claim">{inf.claim}</span>
                </div>
                <p className="inf-reasoning"><strong>Reasoning:</strong> {inf.reasoning}</p>
                {inf.supporting_fact_ids.length > 0 && (
                  <div className="supporting-facts">
                    <span>Supported by Fact(s):</span>
                    {inf.supporting_fact_ids.map((fid) => (
                      <span key={fid} className="fact-link-tag">{fid}</span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* UNKNOWNS PANEL */}
      <div className="evidence-section unknowns-section">
        <h3 className="section-title unknowns-title">
          <HelpCircle size={16} /> UNKNOWN / UNRECORDED INFORMATION
        </h3>
        {report.unknowns.length === 0 ? (
          <p className="empty-section">No unrecorded topics reported.</p>
        ) : (
          <div className="unknowns-list">
            {report.unknowns.map((unk, idx) => (
              <div key={idx} className="unknown-card">
                <strong>{unk.topic}:</strong> {unk.explanation}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* RELATED DEPENDENCIES & TESTS */}
      {(report.related_files.length > 0 || report.related_commits.length > 0) && (
        <div className="evidence-section dependencies-section">
          <h3 className="section-title">
            <FileText size={16} /> RELATED FILES & COMMITS
          </h3>
          <div className="rel-grid">
            {report.related_files.length > 0 && (
              <div>
                <h5>Related Files / Usages / Tests:</h5>
                <ul className="rel-list">
                  {report.related_files.map((rf) => (
                    <li key={rf}>{rf}</li>
                  ))}
                </ul>
              </div>
            )}
            {report.related_commits.length > 0 && (
              <div>
                <h5>Related Commit Hashes:</h5>
                <div className="commit-hashes">
                  {report.related_commits.map((hash) => (
                    <span key={hash} className="commit-hash-pill" title={hash}>
                      {hash.substring(0, 8)}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
