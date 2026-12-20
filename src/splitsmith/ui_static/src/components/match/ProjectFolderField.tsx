/**
 * Where a new match is saved: the parent folder (picked, and remembered by
 * the server from the last create) and the folder name. Both create tabs
 * render this one block. Hosted picks its own location, so it renders
 * nothing there and reports a valid value with no folder.
 */
import { FolderOpen } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";

import { FolderPicker } from "@/components/FolderPicker";
import { Button, Label, inputClass } from "@/components/ui";
import { api } from "@/lib/api";
import { slugify } from "@/lib/slugify";

export interface ProjectFolderValue {
  /** The folder to create; null hosted, or while it cannot be created. */
  projectFolder: string | null;
  valid: boolean;
}

interface Props {
  hostedMode: boolean;
  /** The folder name follows this until the user edits the name. */
  matchName: string;
  onChange: (value: ProjectFolderValue) => void;
}

const FALLBACK_PARENT = "~/Splitsmith";

export function projectFolderPath(parentDir: string, slug: string): string {
  const trimmed = parentDir.replace(/\/+$/, "");
  return `${trimmed || "."}/${slug}`;
}

/** Null when ``slug`` can name the new folder, otherwise why not. */
export function slugProblem(slug: string, existing: ReadonlySet<string>): string | null {
  const trimmed = slug.trim();
  if (!trimmed) return "Folder name can't be empty";
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(trimmed)) {
    return "Use kebab-case: lowercase letters, digits, hyphens";
  }
  if (existing.has(trimmed)) return "A match folder by that name already exists";
  return null;
}

export function ProjectFolderField({ hostedMode, matchName, onChange }: Props) {
  const [parentDir, setParentDir] = useState<string | null>(null);
  const [missing, setMissing] = useState(false);
  const [slug, setSlug] = useState("");
  const [slugDirty, setSlugDirty] = useState(false);
  const [showSlugError, setShowSlugError] = useState(false);
  const [existingLeaves, setExistingLeaves] = useState<Set<string>>(new Set());
  const [pickerOpen, setPickerOpen] = useState(false);

  useEffect(() => {
    if (hostedMode) return;
    let cancelled = false;
    api
      .getCreateMatchSettings()
      .then((s) => {
        if (cancelled) return;
        setParentDir(s.parent_dir);
        setMissing(!s.exists);
      })
      .catch(() => {
        if (!cancelled) setParentDir(FALLBACK_PARENT);
      });
    // Known match folders, so a taken name is flagged before Create. A
    // hint only: the server refuses a duplicate either way.
    api
      .getRecentProjectsDetail()
      .then((projects) => {
        if (cancelled) return;
        const leaves = new Set<string>();
        for (const p of projects) {
          const leaf = p.path.split("/").filter(Boolean).pop();
          if (leaf) leaves.add(leaf);
        }
        setExistingLeaves(leaves);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [hostedMode]);

  useEffect(() => {
    if (slugDirty) return;
    setSlug(matchName.trim() ? slugify(matchName) : "");
    setShowSlugError(false);
  }, [matchName, slugDirty]);

  const problem = useMemo(() => slugProblem(slug, existingLeaves), [slug, existingLeaves]);
  const projectFolder = parentDir && slug && !missing ? projectFolderPath(parentDir, slug) : null;
  const valid = hostedMode || (projectFolder !== null && problem === null);

  const report = useRef(onChange);
  report.current = onChange;
  useEffect(() => {
    report.current({ projectFolder: hostedMode ? null : projectFolder, valid });
  }, [hostedMode, projectFolder, valid]);

  if (hostedMode) return null;

  const slugError = showSlugError ? problem : null;
  return (
    <div className="flex flex-col gap-3 rounded-lg border border-rule bg-surface-3 px-4 py-3.5">
      <div className="flex items-center justify-between gap-3">
        <div className="min-w-0">
          <Label>Parent folder</Label>
          <div className="mt-0.5 truncate font-mono text-sm text-ink-2">{parentDir ?? "..."}</div>
        </div>
        <Button type="button" size="sm" onClick={() => setPickerOpen(true)}>
          <FolderOpen />
          Change...
        </Button>
      </div>
      {missing && (
        <p role="alert" className="text-sm text-destructive">
          Folder not found: {parentDir}. Pick where matches go.
        </p>
      )}
      <div className="border-t border-rule pt-3">
        <label htmlFor="project-folder-name">
          <Label>Folder name</Label>
        </label>
        <input
          id="project-folder-name"
          type="text"
          value={slug}
          onChange={(e) => {
            setSlug(e.target.value);
            setSlugDirty(true);
            // Not while typing: the message shows on blur.
            setShowSlugError(false);
          }}
          onBlur={() => {
            // Snap "Bromma Classifier 2026" to the form the server would use.
            if (slug.trim()) setSlug(slugify(slug));
            setShowSlugError(true);
          }}
          spellCheck={false}
          aria-invalid={slugError != null}
          aria-describedby={slugError ? "project-folder-name-error" : undefined}
          className={`${inputClass} mt-1 font-mono`}
        />
        {slugError && (
          <p id="project-folder-name-error" role="alert" className="mt-1.5 text-sm text-destructive">
            {slugError}
          </p>
        )}
      </div>
      {projectFolder && (
        <div className="border-t border-rule pt-3">
          <Label>Will create</Label>
          <div className="mt-0.5 truncate font-mono text-sm text-ink">{projectFolder}/</div>
        </div>
      )}
      {pickerOpen && (
        <FolderPicker
          unbound
          contentMode="directories"
          title="Pick a parent folder"
          subtitle="The match folder will be created inside the folder you choose."
          initialPath={parentDir && !missing && !parentDir.startsWith("~") ? parentDir : null}
          allowEmptyFolder
          folderLabel="Use this folder"
          onCommitFolder={(picked) => {
            setParentDir(picked);
            setMissing(false);
            return Promise.resolve();
          }}
          onClose={() => setPickerOpen(false)}
        />
      )}
    </div>
  );
}
