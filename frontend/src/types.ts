export interface RepoInfo {
  repo_path: string;
  repo_name: string;
  current_branch: string;
  commit_count: number;
  is_github: boolean;
  files: string[];
}


export interface CodeElement {
  name: string;
  element_type: string;
  line_start: number;
  line_end: number;
  docstring?: string;
  parameters: string[];
  returns?: string;
  parent?: string;
  code_snippet?: string;
}

export interface Fact {
  id: string;
  category: string;
  description: string;
  source: string;
  metadata?: Record<string, any>;
}

export interface Inference {
  id: string;
  claim: string;
  supporting_fact_ids: string[];
  reasoning: string;
}

export interface UnknownInfo {
  topic: string;
  explanation: string;
}

export interface TimelineItem {
  date: string;
  commit_hash: string;
  short_hash: string;
  author: string;
  event_description: string;
  impact: string;
}

export interface ArchaeologyReport {
  target_file: string;
  target_element: string;
  element_type: string;
  summary: string;
  purpose: string;
  confidence: 'High' | 'Medium' | 'Low' | 'Insufficient Evidence';
  facts: Fact[];
  inferences: Inference[];
  unknowns: UnknownInfo[];
  timeline: TimelineItem[];
  related_files: string[];
  related_commits: string[];
  insufficient_evidence_reason?: string;
}
