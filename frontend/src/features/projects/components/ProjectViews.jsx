import React, { useState, useEffect } from "react";
import { apiRequest } from "../../../lib/api-client";
import { Folder, Plus, Loader2, X, ArrowRight, FolderKanban, Calendar } from "lucide-react";

export function ProjectGrid({ workspaceId }) {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const fetchProjects = async () => {
    setLoading(true);
    try {
      const data = await apiRequest(`/workspaces/${workspaceId}/projects`);
      setProjects(data);
    } catch (err) {
      setError(err.message || "Failed to load projects.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (workspaceId) {
      fetchProjects();
    }
  }, [workspaceId]);

  const handleProjectCreated = (newProject) => {
    setProjects((prev) => [newProject, ...prev]);
    setIsModalOpen(false);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between border-b border-border/40 pb-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-white">Projects</h1>
          <p className="text-sm text-muted-foreground mt-1">
            Manage codebases, documentation bases, and issues grouped by projects
          </p>
        </div>
        <button
          onClick={() => setIsModalOpen(true)}
          className="flex items-center gap-2 bg-primary hover:bg-primary/90 text-white px-4 py-2 text-sm font-semibold rounded-lg cursor-pointer transition-colors"
        >
          <Plus className="w-4 h-4" />
          New Project
        </button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-48">
          <Loader2 className="w-8 h-8 animate-spin text-primary" />
        </div>
      ) : error ? (
        <div className="p-4 bg-destructive/10 border border-destructive/20 text-destructive text-sm rounded-lg text-center">
          {error}
        </div>
      ) : projects.length === 0 ? (
        <div className="text-center py-16 border border-dashed border-border rounded-xl">
          <FolderKanban className="w-12 h-12 text-muted-foreground/60 mx-auto mb-4" />
          <h3 className="text-lg font-semibold text-white">No projects found</h3>
          <p className="text-sm text-muted-foreground mt-1 mb-6">
            Create a project to start syncing GitHub repositories and indexing documents.
          </p>
          <button
            onClick={() => setIsModalOpen(true)}
            className="inline-flex items-center gap-2 bg-secondary hover:bg-secondary/80 text-white px-4 py-2 text-sm font-semibold rounded-lg cursor-pointer transition-colors border border-border"
          >
            <Plus className="w-4 h-4" />
            Create First Project
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project) => (
            <div
              key={project.id}
              className="glass-panel glass-panel-hover p-6 rounded-xl flex flex-col justify-between h-48"
            >
              <div>
                <div className="flex items-center gap-2 mb-3 text-primary">
                  <Folder className="w-5 h-5" />
                  <h3 className="font-bold text-white text-md truncate">{project.name}</h3>
                </div>
                <p className="text-sm text-muted-foreground line-clamp-3 mb-4">
                  {project.description || "No project description provided."}
                </p>
              </div>
              <div className="flex items-center justify-between border-t border-border/30 pt-3 text-xs text-muted-foreground">
                <div className="flex items-center gap-1">
                  <Calendar className="w-3.5 h-3.5" />
                  <span>{new Date(project.created_at).toLocaleDateString()}</span>
                </div>
                <button className="text-primary hover:underline font-semibold flex items-center gap-1">
                  Open Project
                  <ArrowRight className="w-3 h-3" />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {isModalOpen && (
        <CreateProjectModal
          workspaceId={workspaceId}
          onClose={() => setIsModalOpen(false)}
          onSuccess={handleProjectCreated}
        />
      )}
    </div>
  );
}

export function CreateProjectModal({ workspaceId, onClose, onSuccess }) {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);

    try {
      const data = await apiRequest(`/workspaces/${workspaceId}/projects`, {
        method: "POST",
        body: { name, description }
      });
      if (onSuccess) {
        onSuccess(data);
      }
    } catch (err) {
      setError(err.message || "Failed to create project.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 backdrop-blur-sm flex items-center justify-center z-50 p-4">
      <div className="w-full max-w-md bg-slate-900 border border-border p-6 rounded-2xl shadow-2xl relative">
        <button
          onClick={onClose}
          className="absolute top-4 right-4 text-muted-foreground hover:text-white transition-colors cursor-pointer"
        >
          <X className="w-5 h-5" />
        </button>

        <h3 className="text-xl font-bold text-white mb-2">Create New Project</h3>
        <p className="text-sm text-muted-foreground mb-6">
          Group related repositories and documentation.
        </p>

        {error && (
          <div className="p-3 mb-4 bg-destructive/10 border border-destructive/20 text-destructive text-sm rounded-lg text-center">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
              Project Name
            </label>
            <input
              type="text"
              required
              placeholder="e.g. core-backend"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-secondary/50 border border-border focus:border-primary focus:ring-1 focus:ring-primary rounded-lg py-2.5 px-4 text-sm text-white placeholder-muted-foreground outline-none transition-all"
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-2">
              Description (Optional)
            </label>
            <textarea
              rows={3}
              placeholder="e.g. Microservice backend handles security, payment, and analytics interfaces"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full bg-secondary/50 border border-border focus:border-primary focus:ring-1 focus:ring-primary rounded-lg py-2.5 px-4 text-sm text-white placeholder-muted-foreground outline-none transition-all resize-none"
            />
          </div>

          <div className="flex items-center justify-end gap-3 mt-6">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 text-sm text-muted-foreground hover:text-white transition-colors border border-border rounded-lg cursor-pointer"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={loading || name.trim().length < 2}
              className="flex items-center gap-1.5 bg-primary hover:bg-primary/90 text-white px-4 py-2 text-sm font-semibold rounded-lg cursor-pointer transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <>
                  Create Project
                  <Plus className="w-4 h-4" />
                </>
              )}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
