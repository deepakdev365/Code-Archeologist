import React, { useState, useEffect } from 'react';
import { RepoInfo, CodeElement, ArchaeologyReport } from './types';
import { registerRepository, getFileContent, discoverElements, analyzeArchaeology } from './api';
import { RepoHeader } from './components/RepoHeader';
import { FileBrowser } from './components/FileBrowser';
import { CodeViewer } from './components/CodeViewer';
import { EvidencePanel } from './components/EvidencePanel';

export default function App() {
  const [repoInfo, setRepoInfo] = useState<RepoInfo | null>(null);
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [fileContent, setFileContent] = useState<string>('');
  const [elements, setElements] = useState<CodeElement[]>([]);
  const [selectedElement, setSelectedElement] = useState<string | null>(null);
  const [report, setReport] = useState<ArchaeologyReport | null>(null);

  const [loadingRepo, setLoadingRepo] = useState(false);
  const [loadingContent, setLoadingContent] = useState(false);
  const [loadingAnalysis, setLoadingAnalysis] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Auto-load root repo on initial start
  useEffect(() => {
    handleLoadRepo('.');
  }, []);

  const handleLoadRepo = async (pathOrUrl: string) => {
    setLoadingRepo(true);
    setErrorMsg(null);
    try {
      const info = await registerRepository(pathOrUrl);
      setRepoInfo(info);
      setReport(null);
      setSelectedElement(null);

      if (info.files.length > 0) {
        handleSelectFile(info.files[0], info.repo_path);
      } else {
        setSelectedFile(null);
        setFileContent('');
        setElements([]);
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to load repository');
    } finally {
      setLoadingRepo(false);
    }
  };

  const handleSelectFile = async (filePath: string, currentRepoPath?: string) => {
    const repoPath = currentRepoPath || repoInfo?.repo_path;
    if (!repoPath) return;

    setSelectedFile(filePath);
    setSelectedElement(null);
    setReport(null);
    setLoadingContent(true);
    setErrorMsg(null);

    try {
      const contentRes = await getFileContent(repoPath, filePath);
      setFileContent(contentRes.content);

      const elemRes = await discoverElements(repoPath, filePath);
      setElements(elemRes.elements || []);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to read file');
    } finally {
      setLoadingContent(false);
    }
  };

  const handleInvestigate = async () => {
    if (!repoInfo || !selectedFile) return;

    setLoadingAnalysis(true);
    setErrorMsg(null);
    try {
      const res = await analyzeArchaeology(
        repoInfo.repo_path,
        selectedFile,
        selectedElement || undefined
      );
      setReport(res);
    } catch (err: any) {
      setErrorMsg(err.message || 'Investigation failed');
    } finally {
      setLoadingAnalysis(false);
    }
  };

  return (
    <div className="app-layout">
      <RepoHeader
        repoInfo={repoInfo}
        onLoadRepo={handleLoadRepo}
        loading={loadingRepo}
      />

      {errorMsg && (
        <div className="error-banner">
          <span>⚠️ {errorMsg}</span>
          <button className="close-err" onClick={() => setErrorMsg(null)}>✕</button>
        </div>
      )}

      <main className="main-workspace">
        <FileBrowser
          files={repoInfo?.files || []}
          selectedFile={selectedFile}
          onSelectFile={(f) => handleSelectFile(f)}
        />

        <div className="center-inspector">
          <CodeViewer
            filePath={selectedFile}
            content={fileContent}
            elements={elements}
            selectedElement={selectedElement}
            onSelectElement={setSelectedElement}
            onInvestigate={handleInvestigate}
            loadingAnalysis={loadingAnalysis}
          />
        </div>

        <div className="right-evidence">
          <EvidencePanel
            report={report}
            loading={loadingAnalysis}
          />
        </div>
      </main>
    </div>
  );
}
