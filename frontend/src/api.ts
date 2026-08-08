import { RepoInfo, CodeElement, ArchaeologyReport } from './types';

async function safeFetchJson<T>(url: string, options?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(url, options);
  } catch (err: any) {
    throw new Error('Backend server is unreachable. Please ensure FastAPI server is running on http://127.0.0.1:8000');
  }

  const text = await res.text();
  let data: any = null;

  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      // Body was non-JSON (e.g. HTML proxy error or plain text error)
    }
  }

  if (!res.ok) {
    const errorDetail = data?.detail || data?.message || (text && text.length < 200 ? text : `HTTP Error ${res.status}`);
    throw new Error(errorDetail);
  }

  if (!data) {
    throw new Error(`Empty or invalid JSON response from server (HTTP ${res.status})`);
  }

  return data as T;
}

export async function registerRepository(pathOrUrl: string): Promise<RepoInfo> {
  return safeFetchJson<RepoInfo>('/api/repos/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ path_or_url: pathOrUrl }),
  });
}

export async function getFileContent(repoPath: string, filePath: string): Promise<{ content: string; line_count: number }> {
  const params = new URLSearchParams({ repo_path: repoPath, file_path: filePath });
  return safeFetchJson<{ content: string; line_count: number }>(`/api/repos/file-content?${params.toString()}`);
}

export async function discoverElements(repoPath: string, filePath: string): Promise<{ elements: CodeElement[]; language: string }> {
  return safeFetchJson<{ elements: CodeElement[]; language: string }>('/api/repos/elements', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ repo_path: repoPath, file_path: filePath }),
  });
}

export async function analyzeArchaeology(
  repoPath: string,
  filePath: string,
  elementName?: string
): Promise<ArchaeologyReport> {
  return safeFetchJson<ArchaeologyReport>('/api/archaeology/analyze', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      repo_path: repoPath,
      file_path: filePath,
      element_name: elementName || null,
    }),
  });
}
