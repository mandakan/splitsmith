/**
 * What a shot's gap was, as the chip every shot list shows: its interval
 * class, or Make-up when it is marked one. Nothing on an unclassified shot.
 */
import { Chip } from "@/components/ui/Chip";
import type { CoachShot } from "@/lib/api";
import { budgetClass, BUDGET_LABEL, BUDGET_TICK } from "@/lib/timeBudget";

export function ShotClassChip({ shot }: { shot: Pick<CoachShot, "interval_class" | "makeup"> }) {
  const cls = budgetClass(shot);
  return cls === "unclassified" ? null : <Chip tick={BUDGET_TICK[cls]}>{BUDGET_LABEL[cls]}</Chip>;
}
