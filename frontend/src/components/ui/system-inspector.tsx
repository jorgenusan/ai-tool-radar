"use client";

import { useState, useEffect } from "react";
import { X, ExternalLink, Activity, RotateCcw, ChevronLeft, ChevronRight } from "lucide-react";
import { 
  Sheet, 
  SheetContent, 
  SheetHeader, 
  SheetTitle,
  SheetDescription 
} from "@/components/ui/sheet";
import { 
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Tool } from "@/types/database";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface InspectorFormData {
  name: string;
  short_description: string;
  long_description: string;
  resource_type: string;
  main_categories: string;
  technical_level: string;
  business_model: string;
  needs_review: boolean;
}

interface SystemInspectorProps {
  tool: Tool | null;
  onClose: () => void;
  onUpdate?: (updatedTool: Tool) => void;
  onDelete?: (deletedId: string) => void;
  onNext?: () => void;
  onPrevious?: () => void;
}

export function SystemInspector({ tool, onClose, onUpdate, onDelete, onNext, onPrevious }: SystemInspectorProps) {
  const [isEditing, setIsEditing] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [formData, setFormData] = useState<InspectorFormData | null>(null);

  // ... useEffect logic ...

  const handleDelete = async () => {
    if (!tool) return;

    setIsDeleting(true);
    try {
      const response = await fetch(`${API_BASE_URL}/v1/resources/${tool.id}`, {
        method: "DELETE",
      });

      if (response.ok) {
        if (onDelete) onDelete(tool.id);
        onClose();
      } else {
        console.error("Failed to delete resource");
      }
    } catch (error) {
      console.error("Error deleting resource:", error);
    } finally {
      setIsDeleting(false);
    }
  };

  // Keyboard navigation within the inspector
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!tool || isEditing) return;
      
      if (e.key === "ArrowRight" && onNext) {
        onNext();
      } else if (e.key === "ArrowLeft" && onPrevious) {
        onPrevious();
      }
    };

    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [tool, isEditing, onNext, onPrevious]);

  useEffect(() => {
    if (tool) {
      setFormData({
        name: tool.name,
        short_description: tool.short_description,
        long_description: tool.long_description || "",
        resource_type: tool.resource_type,
        main_categories: tool.main_categories?.join(", ") || "",
        technical_level: tool.technical_level || "",
        business_model: tool.business_model || "",
        needs_review: tool.needs_review || false,
      });
      setIsEditing(false);
    }
  }, [tool]);

  if (!tool) return null;

  const handleSave = async () => {
    if (!formData) return;
    setIsSaving(true);
    try {
      const payload = {
        ...formData,
        main_categories: formData.main_categories.split(",").map((c: string) => c.trim()).filter(Boolean),
      };

      const response = await fetch(`${API_BASE_URL}/v1/resources/${tool.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (response.ok) {
        const updatedTool = await response.json();
        if (onUpdate) onUpdate(updatedTool);
        setIsEditing(false);
      } else {
        console.error("Failed to update resource");
      }
    } catch (error) {
      console.error("Error updating resource:", error);
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <Sheet open={!!tool} onOpenChange={(open) => !open && onClose()}>
      <SheetContent 
        side="right" 
        className="w-full sm:max-w-[500px] p-0 border-l border-border-main bg-surface flex flex-col gap-0 rounded-none overflow-hidden"
        showCloseButton={false}
      >
        <SheetHeader className="h-14 flex flex-row items-center justify-between border-b border-border-main px-6 py-0 space-y-0 shrink-0">
          <div className="flex items-center gap-4">
            <SheetTitle className="font-mono text-[10px] tracking-widest text-accent uppercase font-normal">
              SYSTEM_INSPECTOR_v3 // {isEditing ? "EDIT_MODE" : "ANALYSIS_MODE"}
            </SheetTitle>
            
            {!isEditing && (
              <div className="flex items-center border-l border-border-main ml-2 pl-4 gap-1">
                <button 
                  onClick={onPrevious}
                  disabled={!onPrevious}
                  className="p-1 text-text-dim hover:text-white disabled:opacity-20 transition-colors"
                  title="Previous [Left Arrow]"
                >
                  <ChevronLeft className="h-4 w-4" />
                </button>
                <button 
                  onClick={onNext}
                  disabled={!onNext}
                  className="p-1 text-text-dim hover:text-white disabled:opacity-20 transition-colors"
                  title="Next [Right Arrow]"
                >
                  <ChevronRight className="h-4 w-4" />
                </button>
              </div>
            )}
          </div>
          <button 
            onClick={onClose}
            className="flex items-center gap-2 font-mono text-[10px] text-text-dim hover:text-white transition-colors"
          >
            [ESC] <X className="h-4 w-4" />
          </button>
        </SheetHeader>

        <div className="flex-1 overflow-y-auto p-8 custom-scrollbar">
          {isEditing && formData ? (
            <div className="flex flex-col gap-8">
              <section>
                <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Resource_Name</label>
                <input 
                  className="w-full border border-border-main bg-surface-alt p-3 font-mono text-xl text-white outline-none focus:border-accent"
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                />
              </section>

              <section>
                <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Short_Description</label>
                <textarea 
                  className="w-full border border-border-main bg-surface-alt p-3 font-mono text-sm text-text-dim outline-none focus:border-accent min-h-[80px]"
                  value={formData.short_description}
                  onChange={(e) => setFormData({ ...formData, short_description: e.target.value })}
                />
              </section>

              <section>
                <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Long_Description</label>
                <textarea 
                  className="w-full border border-border-main bg-surface-alt p-3 font-mono text-sm text-text-dim outline-none focus:border-accent min-h-[150px]"
                  value={formData.long_description}
                  onChange={(e) => setFormData({ ...formData, long_description: e.target.value })}
                />
              </section>

              <section className="grid grid-cols-2 gap-4">
                <div>
                  <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Resource_Type</label>
                  <select 
                    className="w-full border border-border-main bg-surface-alt p-3 font-mono text-xs text-white outline-none focus:border-accent"
                    value={formData.resource_type}
                    onChange={(e) => setFormData({ ...formData, resource_type: e.target.value })}
                  >
                    <option value="tool">TOOL</option>
                    <option value="model">MODEL</option>
                    <option value="api">API</option>
                    <option value="framework">FRAMEWORK</option>
                    <option value="paper">PAPER</option>
                    <option value="article">ARTICLE</option>
                    <option value="docs">DOCS</option>
                    <option value="repo">REPO</option>
                  </select>
                </div>
                <div>
                  <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Technical_Level</label>
                  <input 
                    className="w-full border border-border-main bg-surface-alt p-3 font-mono text-xs text-white outline-none focus:border-accent"
                    value={formData.technical_level}
                    onChange={(e) => setFormData({ ...formData, technical_level: e.target.value })}
                  />
                </div>
              </section>

              <section>
                <label className="mb-2 block font-mono text-[10px] text-accent uppercase">Main_Categories</label>
                <input 
                  className="w-full border border-border-main bg-surface-alt p-3 font-mono text-xs text-white outline-none focus:border-accent"
                  value={formData.main_categories}
                  onChange={(e) => setFormData({ ...formData, main_categories: e.target.value })}
                  placeholder="cat1, cat2..."
                />
              </section>

              <section className="flex items-center gap-4 border border-yellow-500/20 bg-yellow-500/5 p-4">
                <Checkbox 
                  id="edit-review" 
                  checked={formData.needs_review}
                  onCheckedChange={(checked) => setFormData({ ...formData, needs_review: !!checked })}
                  className="border-yellow-500/50 data-[state=checked]:bg-yellow-500 data-[state=checked]:text-black"
                />
                <label htmlFor="edit-review" className="font-mono text-xs text-yellow-500 uppercase cursor-pointer">
                  Mark for manual review
                </label>
              </section>

              <div className="flex gap-4">
                <Button 
                  onClick={handleSave}
                  disabled={isSaving}
                  variant="outline"
                  className="flex-1 h-14 font-mono text-sm font-black uppercase border-accent text-accent hover:bg-accent/10 transition-all"
                >
                  {isSaving ? "SAVING_STREAM..." : "COMMIT_CHANGES"}
                </Button>
                <Button 
                  variant="outline"
                  onClick={() => setIsEditing(false)}
                  className="h-14 px-6 border-border-main font-mono text-[10px] hover:bg-surface-alt"
                >
                  <RotateCcw className="h-4 w-4" />
                </Button>
              </div>
            </div>
          ) : (
            <>
              <section className="mb-12">
                <span className="mono-tag mb-4 inline-block border border-accent/20 bg-accent-dim px-2 py-0.5 text-accent">
                  METADATA_ANALYSIS
                </span>
                <h1 className="mb-4 text-4xl font-black tracking-tighter text-white">
                  {tool.name}
                </h1>
                
                <div className="mb-8 border border-border-main bg-surface-alt p-6">
                  <span className="mb-2 block font-mono text-[10px] text-text-dim uppercase">
                    INTERNAL_CONFIDENCE_SCORE
                  </span>
                  <div className="font-mono text-3xl font-bold text-accent">
                    {tool.confidence_score != null ? +tool.confidence_score.toFixed(2) : "0.98"}
                  </div>
                </div>

                <SheetDescription className="text-base leading-relaxed text-text-dim">
                  {tool.long_description || tool.short_description}
                </SheetDescription>
              </section>

              <section className="mb-12">
                <span className="mb-4 block font-mono text-[10px] text-accent uppercase tracking-tighter">
                  TECHNICAL_SPEC_SHEET
                </span>
                <div className="grid grid-cols-1 gap-6 border border-border-main p-6">
                  <div className="flex flex-col gap-1">
                    <span className="font-mono text-[9px] text-text-dim uppercase">Resource_Type</span>
                    <span className="font-mono text-sm text-foreground uppercase">
                      {tool.resource_type || "GENERAL_TOOL"}
                    </span>
                  </div>
                  {tool.resource_type === 'paper' && Boolean(tool.type_specific?.citations) && (
                    <div className="flex flex-col gap-1">
                      <span className="font-mono text-[9px] text-text-dim uppercase">Citations</span>
                      <span className="font-mono text-sm text-foreground uppercase">
                        {String(tool.type_specific!.citations)}
                      </span>
                    </div>
                  )}
                  <div className="flex flex-col gap-1">
                    <span className="font-mono text-[9px] text-text-dim uppercase">Categories</span>
                    <span className="font-mono text-sm text-foreground uppercase">
                      {tool.main_categories?.join(", ") || "N/A"}
                    </span>
                  </div>
                  <div className="flex flex-col gap-1">
                    <span className="font-mono text-[9px] text-text-dim uppercase">Implementation_Status</span>
                    <span className="font-mono text-sm text-foreground uppercase">
                      {tool.review_status || "AUTO_PUBLISHED"}
                      {tool.needs_review && <span className="ml-2 text-yellow-500 text-[10px]">[NEEDS_REVIEW]</span>}
                    </span>
                  </div>
                  <div className="flex flex-col gap-1">
                    <span className="font-mono text-[9px] text-text-dim uppercase">Detected_Architecture</span>
                    <span className="font-mono text-sm text-foreground">
                      {tool.stack_detected?.join(", ") || "N/A"}
                    </span>
                  </div>
                </div>
              </section>

              <section className="mb-12">
                <span className="mb-4 block font-mono text-[10px] text-accent uppercase tracking-tighter">
                  ACTIONS_AND_UPSTREAM
                </span>
                <div className="flex flex-col gap-4">
                  <Button 
                    asChild
                    className="w-full h-14 font-mono text-sm font-black uppercase text-black"
                  >
                    <a 
                      href={tool.canonical_url || "#"} 
                      target="_blank" 
                      rel="noopener noreferrer"
                    >
                      VISIT_CANONICAL_SOURCE <ExternalLink className="h-4 w-4" />
                    </a>
                  </Button>
                  <Button 
                    variant="outline"
                    onClick={() => setIsEditing(true)}
                    className="w-full h-14 font-mono text-sm font-black uppercase border-accent/50 text-accent/70 hover:border-accent hover:text-accent hover:bg-transparent transition-all"
                  >
                    EDIT_METADATA_STREAM
                  </Button>
                  <AlertDialog>
                    <AlertDialogTrigger asChild>
                      <Button 
                        variant="outline"
                        disabled={isDeleting}
                        className="w-full h-14 font-mono text-sm font-black uppercase border-red-900/50 text-red-500/70 hover:border-red-500 hover:text-red-500 hover:bg-transparent transition-all"
                      >
                        {isDeleting ? "DELETING_NODE..." : "DELETE_METADATA_NODE"}
                      </Button>
                    </AlertDialogTrigger>
                    <AlertDialogContent className="bg-surface border-border-main rounded-none font-mono max-w-[400px]">
                      <AlertDialogHeader>
                        <AlertDialogTitle className="text-red-500 uppercase tracking-tighter">
                          [!] DESTRUCTION_SEQUENCE_INITIALIZED
                        </AlertDialogTitle>
                        <AlertDialogDescription className="text-text-dim text-[11px] leading-relaxed uppercase">
                          You are about to permanently erase: <br />
                          <span className="text-accent font-black text-sm block mt-2 mb-2">
                            &gt; {tool.name.toUpperCase()}
                          </span>
                          This action is <span className="text-red-500 font-bold">irreversible</span>. <br />
                          Confirm system command?
                        </AlertDialogDescription>
                      </AlertDialogHeader>
                      <AlertDialogFooter className="mt-6 gap-4">
                        <AlertDialogCancel className="border-border-main bg-surface-alt text-[10px] uppercase rounded-none hover:bg-white/5 hover:text-white">
                          [ ABORT_SEQUENCE ]
                        </AlertDialogCancel>
                        <AlertDialogAction 
                          onClick={handleDelete}
                          className="bg-red-900/20 border border-red-500 text-red-500 text-[10px] uppercase rounded-none hover:bg-red-500 hover:text-black transition-all"
                        >
                          [ CONFIRM_DELETION ]
                        </AlertDialogAction>
                      </AlertDialogFooter>
                    </AlertDialogContent>
                  </AlertDialog>
                </div>
              </section>
            </>
          )}
        </div>

        <div className="border-t border-border-main p-6 bg-black/40 shrink-0">
           <div className="flex items-center gap-4 font-mono text-[9px] text-text-dim">
              <div className="flex items-center gap-2">
                <Activity className="h-3 w-3 text-accent" />
                SYSTEM_OK
              </div>
              <div>ID_TOKEN: {tool.id.slice(0, 12)}</div>
           </div>
        </div>
      </SheetContent>

      <style jsx>{`
        .custom-scrollbar::-webkit-scrollbar {
          width: 4px;
        }
        .custom-scrollbar::-webkit-scrollbar-track {
          background: transparent;
        }
        .custom-scrollbar::-webkit-scrollbar-thumb {
          background: var(--border);
        }
      `}</style>
    </Sheet>
  );
}

