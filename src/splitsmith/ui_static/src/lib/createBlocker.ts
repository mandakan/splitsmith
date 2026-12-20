/**
 * Why Create match is disabled: the first thing left to do, in the page's
 * own order, or null when the match can be created. Both create tabs show
 * it beside the button, so a disabled Create always says what it needs.
 */
export interface CreateState {
  name: string;
  stageCount: number;
  shooterCount: number;
  /** The folder block's own problem; null when it is fine or hosted. */
  folderProblem: string | null;
}

export function createBlocker(s: CreateState): string | null {
  if (!s.name.trim()) return "Give the match a name.";
  if (s.stageCount === 0) return "Add at least one stage.";
  if (s.shooterCount === 0) return "Pick at least one shooter.";
  return s.folderProblem;
}
