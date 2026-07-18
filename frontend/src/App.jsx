import React, { useState, useEffect } from "react";
import { BrowserRouter, Routes, Route, Navigate, useNavigate, useParams } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { LoginForm, RegisterForm } from "./features/auth/components/AuthForms";
import { WorkspaceSetup, WorkspaceLayout } from "./features/workspaces/components/WorkspaceViews";
import { ProjectGrid } from "./features/projects/components/ProjectViews";
import { apiRequest } from "./lib/api-client";
import {
  Loader2,
  AlertCircle,
  Database,
  Search,
  Network,
  Users,
  Compass,
  GitBranch,
  Cpu,
  Brain,
  UploadCloud,
  CheckCircle,
  TrendingUp,
  History,
  Trash2
} from "lucide-react";

const queryClient = new QueryClient();

// High-Fidelity Placeholder Components to make the SaaS layout feel complete & usable
function DashboardHome({ activeWorkspace }) {
  const [stats, setStats] = useState({ projects: 0, repos: 0, docs: 0, queries: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadStats() {
      if (!activeWorkspace) return;
      try {
        const projects = await apiRequest(`/workspaces/${activeWorkspace.id}/projects`);
        setStats({
          projects: projects.length,
          repos: 0, // In future modules, fetch this
          docs: 0,
          queries: 0
        });
      } catch (e) {
        console.error("Failed to load dashboard metrics", e);
      } finally {
        setLoading(false);
      }
    }
    loadStats();
  }, [activeWorkspace]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-primary" />
      </div>
    );
  }

  const statCards = [
    { title: "Total Projects", value: stats.projects, icon: Database, color: "text-blue-500", desc: "Active workspace groups" },
    { title: "Connected Repositories", value: stats.repos, icon: GitBranch, color: "text-indigo-500", desc: "Monitored GitHub repos" },
    { title: "Indexed Documents", value: stats.docs, icon: Cpu, color: "text-purple-500", desc: "PDFs, ADRs, schematics" },
    { title: "AI Queries Run", value: stats.queries, icon: Brain, color: "text-teal-500", desc: "Grounded engineering answers" }
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-white">Workspace Overview</h1>
        <p className="text-sm text-muted-foreground mt-1">
          Real-time status of your engineering intelligence ingestion pipeline.
        </p>
      </div>

      {/* Stats Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div key={card.title} className="glass-panel p-6 rounded-xl flex flex-col justify-between">
              <div className="flex items-center justify-between mb-4">
                <span className="text-xs font-semibold text-muted-foreground uppercase tracking-wider">{card.title}</span>
                <Icon className={`w-5 h-5 ${card.color}`} />
              </div>
              <div>
                <span className="text-3xl font-bold text-white">{card.value}</span>
                <span className="block text-xs text-muted-foreground mt-1">{card.desc}</span>
              </div>
            </div>
          );
        })}
      </div>

      {/* Quick Setup Checklist */}
      <div className="glass-panel p-6 rounded-xl space-y-4">
        <h3 className="text-lg font-bold text-white">Getting Started with CodeSphere AI</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="border border-border/40 p-4 rounded-lg bg-secondary/10 flex gap-3">
            <span className="w-6 h-6 rounded-full bg-primary/20 text-primary flex items-center justify-center font-bold text-xs flex-shrink-0">1</span>
            <div>
              <h4 className="font-semibold text-sm text-white">Create a Project</h4>
              <p className="text-xs text-muted-foreground mt-1">Group repositories and documents inside your active workspace.</p>
            </div>
          </div>
          <div className="border border-border/40 p-4 rounded-lg bg-secondary/10 flex gap-3">
            <span className="w-6 h-6 rounded-full bg-secondary text-muted-foreground flex items-center justify-center font-bold text-xs flex-shrink-0">2</span>
            <div>
              <h4 className="font-semibold text-sm text-white">Connect Repos & Docs</h4>
              <p className="text-xs text-muted-foreground mt-1">Hook up your GitHub accounts or upload engineering handbooks.</p>
            </div>
          </div>
          <div className="border border-border/40 p-4 rounded-lg bg-secondary/10 flex gap-3">
            <span className="w-6 h-6 rounded-full bg-secondary text-muted-foreground flex items-center justify-center font-bold text-xs flex-shrink-0">3</span>
            <div>
              <h4 className="font-semibold text-sm text-white">Ask Copilot</h4>
              <p className="text-xs text-muted-foreground mt-1">Consult the GraphRAG pipeline to query complex systems architecture.</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function RepositoriesPlaceholder() {
  return (
    <div className="text-center py-16 border border-dashed border-border rounded-xl">
      <GitBranch className="w-12 h-12 text-primary mx-auto mb-4" />
      <h3 className="text-lg font-semibold text-white">GitHub Integration (Module 2)</h3>
      <p className="text-sm text-muted-foreground mt-1 mb-6 max-w-md mx-auto">
        Configure repo sync, tree-sitter AST scanning, and incremental code change detection.
      </p>
      <button disabled className="bg-primary/50 text-white px-4 py-2 text-sm font-semibold rounded-lg opacity-50 cursor-not-allowed">
        Connect GitHub
      </button>
    </div>
  );
}

function DocumentManager({ activeWorkspace }) {
  const [documents, setDocuments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = React.useRef(null);
  
  // Projects inside workspace
  const [projects, setProjects] = useState([]);
  const [selectedProjectId, setSelectedProjectId] = useState("");

  const fetchProjectsAndDocs = async () => {
    if (!activeWorkspace) return;
    try {
      const projData = await apiRequest(`/workspaces/${activeWorkspace.id}/projects`);
      setProjects(projData);
      if (projData.length > 0) {
        setSelectedProjectId(projData[0].id);
        const docData = await apiRequest(`/projects/${projData[0].id}/documents`);
        setDocuments(docData);
      } else {
        setDocuments([]);
      }
    } catch (e) {
      console.error(e);
      setError("Failed to load documents");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchProjectsAndDocs();
  }, [activeWorkspace]);

  const fetchDocsForProject = async (projId) => {
    try {
      const docData = await apiRequest(`/projects/${projId}/documents`);
      setDocuments(docData);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    if (selectedProjectId) {
      fetchDocsForProject(selectedProjectId);
      
      // Auto-refresh document ingestion status (e.g. pending/processing)
      const timer = setInterval(async () => {
        try {
          const docData = await apiRequest(`/projects/${selectedProjectId}/documents`);
          setDocuments(docData);
        } catch (e) {
          // Fail silently during polling
        }
      }, 5000);
      
      return () => clearInterval(timer);
    }
  }, [selectedProjectId]);

  const handleUpload = async (e) => {
    const files = e.target.files;
    if (!files || files.length === 0 || !selectedProjectId) return;
    
    setUploading(true);
    setError(null);
    
    try {
      for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const formData = new FormData();
        formData.append("file", file);
        
        await fetch(`http://localhost:8000/api/v1/projects/${selectedProjectId}/documents/upload`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${localStorage.getItem("access_token")}`
          },
          body: formData
        }).then(async res => {
          if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Upload failed");
          }
          return res.json();
        });
      }
      
      fetchDocsForProject(selectedProjectId);
    } catch (e) {
      setError(e.message);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (docId) => {
    if (!confirm("Are you sure you want to delete this document? All parsed chunks will be permanently removed.")) return;
    try {
      await apiRequest(`/documents/${docId}`, { method: "DELETE" });
      setDocuments(prev => prev.filter(d => d.id !== docId));
    } catch (e) {
      setError("Failed to delete document");
    }
  };

  const getStatusBadge = (status, errorMsg) => {
    switch (status) {
      case "completed":
        return <span className="bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 px-2.5 py-0.5 rounded-full text-xs font-semibold">Ready</span>;
      case "processing":
        return (
          <span className="bg-amber-500/10 text-amber-400 border border-amber-500/20 px-2.5 py-0.5 rounded-full text-xs font-semibold flex items-center gap-1.5 animate-pulse">
            <Loader2 className="w-3.5 h-3.5 animate-spin" /> Ingesting
          </span>
        );
      case "failed":
        return (
          <span
            title={errorMsg || "Unknown parsing error"}
            className="bg-destructive/10 text-destructive border border-destructive/20 px-2.5 py-0.5 rounded-full text-xs font-semibold cursor-help"
          >
            Failed
          </span>
        );
      default:
        return <span className="bg-slate-500/10 text-slate-400 border border-slate-500/20 px-2.5 py-0.5 rounded-full text-xs font-semibold">Pending</span>;
    }
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return "0 Bytes";
    const k = 1024;
    const sizes = ["Bytes", "KB", "MB"];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-border/40 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Documents</h1>
          <p className="text-sm text-muted-foreground mt-1">
            Ingest and manage files inside your vector and graph ingestion layers
          </p>
        </div>
      </div>

      {error && (
        <div className="p-3 bg-destructive/10 border border-destructive/20 text-destructive text-sm rounded-lg text-center">
          {error}
        </div>
      )}

      {projects.length === 0 ? (
        <div className="text-center py-16 border border-dashed border-border rounded-xl">
          <AlertCircle className="w-12 h-12 text-muted-foreground/60 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-white">Create a Project First</h3>
          <p className="text-sm text-muted-foreground mt-1">
            Documents must belong to a project. Please create a project inside this workspace first.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Uploader Section */}
          <div className="lg:col-span-1 space-y-4">
            <div className="glass-panel p-6 rounded-xl space-y-4">
              <h3 className="text-md font-bold text-white">Upload New Files</h3>
              
              <div>
                <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
                  Target Project
                </label>
                <select
                  value={selectedProjectId}
                  onChange={(e) => setSelectedProjectId(e.target.value)}
                  className="w-full bg-secondary/50 border border-border focus:border-primary focus:ring-1 focus:ring-primary rounded-lg py-2.5 px-4 text-sm text-white outline-none transition-all cursor-pointer"
                >
                  {projects.map(p => (
                    <option key={p.id} value={p.id}>{p.name}</option>
                  ))}
                </select>
              </div>

              <div
                onClick={() => fileInputRef.current?.click()}
                className="border-2 border-dashed border-border/60 hover:border-primary/60 rounded-xl p-8 text-center cursor-pointer transition-all bg-secondary/10 hover:bg-primary/5 group"
              >
                <input
                  type="file"
                  multiple
                  ref={fileInputRef}
                  onChange={handleUpload}
                  className="hidden"
                  accept=".pdf,.txt,.md,.py,.js,.ts,.sql,.json"
                />
                
                {uploading ? (
                  <div className="space-y-2">
                    <Loader2 className="w-8 h-8 animate-spin text-primary mx-auto" />
                    <p className="text-xs text-white font-medium">Uploading & Hash Checking...</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    <UploadCloud className="w-8 h-8 text-muted-foreground group-hover:text-primary transition-colors mx-auto" />
                    <p className="text-xs text-white font-medium">Drag & drop or click to upload</p>
                    <p className="text-[10px] text-muted-foreground">PDF, Markdown, Text, Code (.py, .js, .ts, .sql)</p>
                  </div>
                )}
              </div>
            </div>
          </div>

          {/* List Section */}
          <div className="lg:col-span-2 space-y-4">
            <div className="glass-panel p-6 rounded-xl">
              <h3 className="text-md font-bold text-white mb-4">Ingested Files</h3>
              
              {loading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 className="w-6 h-6 animate-spin text-primary" />
                </div>
              ) : documents.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-12">No documents indexed in this project yet.</p>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-border/40 text-xs text-muted-foreground uppercase font-semibold">
                        <th className="pb-3">Name</th>
                        <th className="pb-3">Type</th>
                        <th className="pb-3">Size</th>
                        <th className="pb-3">Status</th>
                        <th className="pb-3 text-right">Action</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border/20 text-sm text-white">
                      {documents.map((doc) => (
                        <tr key={doc.id} className="group hover:bg-secondary/10 transition-colors">
                          <td className="py-3.5 pr-2 font-medium truncate max-w-[200px]" title={doc.filename}>
                            {doc.filename}
                          </td>
                          <td className="py-3.5 text-muted-foreground">{doc.file_type.toUpperCase()}</td>
                          <td className="py-3.5 text-muted-foreground">{formatBytes(doc.size_bytes)}</td>
                          <td className="py-3.5">{getStatusBadge(doc.status, doc.error_message)}</td>
                          <td className="py-3.5 text-right">
                            <button
                              onClick={() => handleDelete(doc.id)}
                              className="text-muted-foreground hover:text-destructive p-1 rounded transition-colors cursor-pointer"
                              title="Delete Document"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function ChatPlaceholder() {
  return (
    <div className="text-center py-16 border border-dashed border-border rounded-xl">
      <Brain className="w-12 h-12 text-primary mx-auto mb-4" />
      <h3 className="text-lg font-semibold text-white">Engineering Chat Copilot (Module 3)</h3>
      <p className="text-sm text-muted-foreground mt-1 mb-6 max-w-md mx-auto">
        Enter queries using local GraphRAG, hybrid vector search (PGVector + Elasticsearch), and LLM citation grounding.
      </p>
      <button disabled className="bg-primary/50 text-white px-4 py-2 text-sm font-semibold rounded-lg opacity-50 cursor-not-allowed">
        Open Chat Interface
      </button>
    </div>
  );
}

function AnalyticsPlaceholder() {
  return (
    <div className="text-center py-16 border border-dashed border-border rounded-xl">
      <TrendingUp className="w-12 h-12 text-primary mx-auto mb-4" />
      <h3 className="text-lg font-semibold text-white">System Analytics & Ingestion Stats (Module 4)</h3>
      <p className="text-sm text-muted-foreground mt-1 mb-6 max-w-md mx-auto">
        Observe chunking graphs, entity nodes extracted in Neo4j, token consumption, and storage stats.
      </p>
    </div>
  );
}

function SettingsPlaceholder() {
  return (
    <div className="text-center py-16 border border-dashed border-border rounded-xl">
      <History className="w-12 h-12 text-primary mx-auto mb-4" />
      <h3 className="text-lg font-semibold text-white">Workspace Configuration & API Keys</h3>
      <p className="text-sm text-muted-foreground mt-1 mb-6 max-w-md mx-auto">
        Manage access tokens, LLM model switches (Ollama/llama3 parameters), and clean local database indexing configurations.
      </p>
    </div>
  );
}

function EvaluationPlaceholder() {
  return (
    <div className="text-center py-16 border border-dashed border-border rounded-xl">
      <CheckCircle className="w-12 h-12 text-primary mx-auto mb-4" />
      <h3 className="text-lg font-semibold text-white">AI Evaluation & Grounding Diagnostics (Module 4)</h3>
      <p className="text-sm text-muted-foreground mt-1 mb-6 max-w-md mx-auto">
        Track answer relevancy, context precision, and hallucination scores using Ragas & DeepEval datasets.
      </p>
    </div>
  );
}

// App routing controller
export default function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [workspaces, setWorkspaces] = useState([]);
  const [activeWorkspace, setActiveWorkspace] = useState(null);
  const [checkingAuth, setCheckingAuth] = useState(true);

  const checkAuth = async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      setIsAuthenticated(false);
      setCheckingAuth(false);
      return;
    }

    try {
      // Refresh user profile
      const user = await apiRequest("/auth/me");
      localStorage.setItem("user", JSON.stringify(user));
      setIsAuthenticated(true);
      
      // Load user workspaces
      const wsList = await apiRequest("/workspaces/");
      setWorkspaces(wsList);
      
      if (wsList.length > 0) {
        // Default to first workspace
        setActiveWorkspace(wsList[0]);
      }
    } catch (e) {
      console.error("Auth check failed", e);
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");
      setIsAuthenticated(false);
    } finally {
      setCheckingAuth(false);
    }
  };

  useEffect(() => {
    checkAuth();
  }, []);

  const handleWorkspaceCreated = (newWorkspace) => {
    setWorkspaces((prev) => [...prev, newWorkspace]);
    setActiveWorkspace(newWorkspace);
    setIsAuthenticated(true);
  };

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user");
    setIsAuthenticated(false);
    setWorkspaces([]);
    setActiveWorkspace(null);
  };

  if (checkingAuth) {
    return (
      <div className="flex h-screen w-screen flex-col items-center justify-center bg-slate-950 text-white">
        <Loader2 className="w-10 h-10 animate-spin text-primary mb-4" />
        <p className="text-sm text-muted-foreground">Connecting to CodeSphere Services...</p>
      </div>
    );
  }

  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          {/* Public Authentication routes */}
          <Route
            path="/login"
            element={
              isAuthenticated ? (
                activeWorkspace ? (
                  <Navigate to={`/w/${activeWorkspace.slug}`} replace />
                ) : (
                  <Navigate to="/create-workspace" replace />
                )
              ) : (
                <div className="flex h-screen w-screen items-center justify-center bg-slate-950 px-4">
                  <LoginForm />
                </div>
              )
            }
          />
          <Route
            path="/register"
            element={
              isAuthenticated ? (
                <Navigate to="/" replace />
              ) : (
                <div className="flex h-screen w-screen items-center justify-center bg-slate-950 px-4">
                  <RegisterForm />
                </div>
              )
            }
          />

          {/* Private Workspace setup route */}
          <Route
            path="/create-workspace"
            element={
              isAuthenticated ? (
                <div className="flex h-screen w-screen items-center justify-center bg-slate-950 px-4">
                  <WorkspaceSetup onWorkspaceCreated={handleWorkspaceCreated} />
                </div>
              ) : (
                <Navigate to="/login" replace />
              )
            }
          />

          {/* Private Workspace Main Dashboards */}
          <Route
            path="/w/:workspaceSlug"
            element={
              isAuthenticated ? (
                activeWorkspace ? (
                  <WorkspaceLayout
                    workspaces={workspaces}
                    activeWorkspace={activeWorkspace}
                    onSelectWorkspace={setActiveWorkspace}
                    onLogout={handleLogout}
                  />
                ) : (
                  <Navigate to="/create-workspace" replace />
                )
              ) : (
                <Navigate to="/login" replace />
              )
            }
          >
            {/* Nested Views */}
            <Route index element={<DashboardHome activeWorkspace={activeWorkspace} />} />
            <Route path="projects" element={<ProjectGrid workspaceId={activeWorkspace?.id} />} />
            <Route path="repos" element={<RepositoriesPlaceholder />} />
            <Route path="docs" element={<DocumentManager activeWorkspace={activeWorkspace} />} />
            <Route path="chat" element={<ChatPlaceholder />} />
            <Route path="analytics" element={<AnalyticsPlaceholder />} />
            <Route path="settings" element={<SettingsPlaceholder />} />
            <Route path="eval" element={<EvaluationPlaceholder />} />
          </Route>

          {/* Root Fallback Redirect */}
          <Route
            path="*"
            element={
              isAuthenticated ? (
                activeWorkspace ? (
                  <Navigate to={`/w/${activeWorkspace.slug}`} replace />
                ) : (
                  <Navigate to="/create-workspace" replace />
                )
              ) : (
                <Navigate to="/login" replace />
              )
            }
          />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  );
}
