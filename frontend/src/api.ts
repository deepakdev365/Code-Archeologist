import { RepoInfo, CodeElement, ArchaeologyReport } from './types';

export async function registerRepository(pathOrUrl: string): Promise<RepoInfo> {
  const res = await fetch('/api/repos/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ path_or_url: pathOrUrl }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to register repository');
  }
  return res.json();
}

export async function getFileContent(repoPath: string, filePath: string): Promise<{ content: string; line_count: number }> {
  const params = new URLSearchParams({ repo_path: repoPath, file_path: filePath });
  const res = await fetch(`/api/repos/file-content?${params.toString()}`);
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to read file content');
  }
  return res.json();
}

export async function discoverElements(repoPath: string, filePath: string): Promise<{ elements: CodeElement[]; language: string }> {
  const res = await fetch('/api/repos/elements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ repo_path: repoPath, file_path: filePath }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to discover code elements');
  }
  return res.json();
}

export async function analyzeArchaeology(
  repoPath: string,
  filePath: string,
  elementName?: string
): Promise<ArchaeologyReport> {
  const res = await fetch('/api/archaeology/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      repo_path: repoPath,
      file_path: filePath,
      element_name: elementName || null,
    }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || 'Failed to generate archaeology report');
  }
  return res.json();
}
