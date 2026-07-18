import React, { useState, useEffect } from "react";
import { Link, useNavigate, NavLink, Outlet, useParams } from "react-router-dom";
import { apiRequest } from "../../../lib/api-client";
import {
  Layers,
  Plus,
  LayoutDashboard,
  FolderKanban,
  GitFork,
  FileText,
  MessageSquare,
  BarChart3,
  Settings,
  ShieldCheck,
  LogOut,
  ChevronDown,
  Loader2,
  FolderGit2
} from "lucide-react";

export function WorkspaceSetup({ onWorkspaceCreated }) {
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const data = await apiRequest("/workspaces/", {
        method: "POST",
        body: { name }
      });
      if (onWorkspaceCreated) {
        onWorkspaceCreated(data);
      }
    } catch (err) {
      setError(err.message || "Failed to create workspace.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-md p-8 glass-panel rounded-2xl shadow-xl">
      <div className="flex flex-col items-center mb-6">
        <div className="p-3 bg-primary/10 text-primary rounded-xl mb-3">
          <Layers className="w-8 h-8" />
        </div>
        <h2 className="text-2xl font-bold tracking-tight text-white">Create a Workspace</h2>
        <p className="text-sm text-muted-foreground mt-1 text-center">
          Workspaces isolate repositories, documents, and query indexes for different teams or organizations
        </p>
      </div>

      {error && (
        <div className="p-3 mb-4 bg-destructive/10 border border-destructive/20 text-destructive text-sm rounded-lg text-center">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
            Workspace Name
          </label>
          <input
            type="text"
            required
            placeholder="e.g. Acme Engineering or SRM Projects"
            value={name}
            onChange={(e) => setName(e.target.value)}
            className="w-full bg-secondary/50 border border-border focus:border-primary focus:ring-1 focus:ring-primary rounded-lg py-2.5 px-4 text-sm text-white placeholder-muted-foreground outline-none transition-all"
          />
        </div>

        <button
          type="submit"
          disabled={loading || name.trim().length < 2}
          className="w-full flex items-center justify-center gap-2 bg-primary hover:bg-primary/95 text-white font-medium py-2.5 rounded-lg transition-colors cursor-pointer disabled:opacity-55 disabled:cursor-not-allowed mt-6"
        >
          {loading ? (
            <Loader2 className="w-5 h-5 animate-spin" />
          ) : (
            <>
              Create Workspace
              <Plus className="w-4 h-4" />
            </>
          )}
        </button>
      </form>
    </div>
  );
}

export function WorkspaceLayout({ workspaces, activeWorkspace, onSelectWorkspace, onLogout }) {
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const user = JSON.parse(localStorage.getItem("user") || "{}");
  const navigate = useNavigate();

  const handleWorkspaceClick = (ws) => {
    onSelectWorkspace(ws);
    setDropdownOpen(false);
    navigate(`/w/${ws.slug}`);
  };

  const menuItems = [
    { name: "Dashboard", path: "", icon: LayoutDashboard },
    { name: "Projects", path: "projects", icon: FolderKanban },
    { name: "Repositories", path: "repos", icon: GitFork },
    { name: "Documents", path: "docs", icon: FileText },
    { name: "Chat", path: "chat", icon: MessageSquare },
    { name: "Analytics", path: "analytics", icon: BarChart3 },
    { name: "Settings", path: "settings", icon: Settings },
    { name: "AI Evaluation", path: "eval", icon: ShieldCheck }
  ];

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-background">
      {/* Sidebar */}
      <aside className="w-64 flex flex-col border-r border-border bg-slate-950 flex-shrink-0">
        {/* Brand Header */}
        <div className="h-16 flex items-center gap-2 px-6 border-b border-border">
          <FolderGit2 className="w-6 h-6 text-primary" />
          <span className="font-bold tracking-tight text-white">CodeSphere AI</span>
        </div>

        {/* Workspace Switcher Dropdown */}
        <div className="px-4 py-4 border-b border-border relative">
          <button
            onClick={() => setDropdownOpen(!dropdownOpen)}
            className="w-full flex items-center justify-between bg-secondary/30 hover:bg-secondary/50 border border-border/60 hover:border-border rounded-lg px-3 py-2 text-sm text-white transition-all cursor-pointer"
          >
            <div className="flex flex-col items-start truncate mr-2">
              <span className="text-xs text-muted-foreground font-semibold">WORKSPACE</span>
              <span className="font-medium truncate max-w-[150px]">
                {activeWorkspace ? activeWorkspace.name : "Select Workspace"}
              </span>
            </div>
            <ChevronDown className="w-4 h-4 text-muted-foreground" />
          </button>

          {dropdownOpen && (
            <div className="absolute left-4 right-4 mt-2 bg-slate-900 border border-border rounded-lg shadow-xl z-50 p-1">
              <div className="max-h-40 overflow-y-auto">
                {workspaces.map((ws) => (
                  <button
                    key={ws.id}
                    onClick={() => handleWorkspaceClick(ws)}
                    className={`w-full text-left px-3 py-2 text-xs rounded hover:bg-secondary/40 text-white truncate cursor-pointer transition-colors ${
                      activeWorkspace?.id === ws.id ? "bg-primary/20 text-primary font-semibold" : ""
                    }`}
                  >
                    {ws.name}
                  </button>
                ))}
              </div>
              <div className="border-t border-border mt-1 pt-1">
                <button
                  onClick={() => {
                    setDropdownOpen(false);
                    navigate("/create-workspace");
                  }}
                  className="w-full flex items-center gap-1.5 px-3 py-2 text-xs rounded text-primary hover:bg-primary/10 transition-colors cursor-pointer text-left"
                >
                  <Plus className="w-3.5 h-3.5" />
                  New Workspace
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Navigation Menu */}
        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {menuItems.map((item) => {
            const Icon = item.icon;
            // Generate link path: e.g. /w/acme or /w/acme/projects
            const linkPath = item.path === "" ? `/w/${activeWorkspace?.slug}` : `/w/${activeWorkspace?.slug}/${item.path}`;
            return (
              <NavLink
                key={item.name}
                to={linkPath}
                end={item.path === ""}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? "bg-primary text-white"
                      : "text-muted-foreground hover:text-white hover:bg-secondary/30"
                  }`
                }
              >
                <Icon className="w-4.5 h-4.5" />
                {item.name}
              </NavLink>
            );
          })}
        </nav>

        {/* User Card & Logout */}
        <div className="p-4 border-t border-border bg-slate-950/80 flex flex-col gap-3">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-primary/20 border border-primary/30 flex items-center justify-center font-bold text-primary">
              {user.full_name ? user.full_name[0].toUpperCase() : user.email?.[0].toUpperCase() || "U"}
            </div>
            <div className="flex flex-col truncate">
              <span className="text-sm font-medium text-white truncate">
                {user.full_name || "Enterprise User"}
              </span>
              <span className="text-xs text-muted-foreground truncate">
                {user.email}
              </span>
            </div>
          </div>
          <button
            onClick={onLogout}
            className="w-full flex items-center justify-center gap-2 border border-border hover:bg-destructive/10 hover:text-destructive hover:border-destructive/35 text-muted-foreground text-xs py-2 rounded-lg cursor-pointer transition-colors mt-1"
          >
            <LogOut className="w-3.5 h-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col overflow-hidden bg-slate-950/20">
        <header className="h-16 flex items-center justify-between px-8 border-b border-border bg-slate-950/30">
          <h2 className="text-md font-semibold text-white tracking-wide uppercase">
            {activeWorkspace?.name}
          </h2>
          <div className="text-xs text-muted-foreground">
            Role: Administrator
          </div>
        </header>
        <div className="flex-1 overflow-y-auto p-8">
          <Outlet />
        </div>
      </main>
    </div>
  );
}
