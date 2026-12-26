/**
 * The active shot on Breakdown (#1371): its ordinal, split, time from the
 * beep and tier, and the interval-class control. Notes and flags are
 * review metadata and stay on Coach (epic #1370); Breakdown edits the
 * class and the make-up mark, the two that move figures. The mark is not on
 * the first shot: there is nothing before it to repair.
 */
import { IntervalClassControl } from "@/components/coach/IntervalClassControl";
import { ShotHeading } from "@/components/coach/ShotHeading";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/Label";
import type { CoachIntervalClass, CoachShot } from "@/lib/api";
import type { GapTier } from "@/lib/splits";

export function ShotIntervalCard({
  shot,
  tier,
  onClassify,
  onMakeup,
  disabled = false,
}: {
  shot: CoachShot;
  tier: GapTier | null;
  onClassify: (cls: CoachIntervalClass) => void;
  onMakeup: (makeup: boolean) => void;
  disabled?: boolean;
}) {
  return (
    <section aria-label={`Shot ${shot.shot_number}`} className="rounded-[10px] border border-rule bg-surface px-3.5 py-3">
      <ShotHeading shot={shot} tier={tier} />
      <Label className="mt-3 block">Interval</Label>
      <IntervalClassControl value={shot.interval_class} onClassify={onClassify} disabled={disabled} className="mt-1.5" />
      {shot.interval_class !== "first_shot" ? (
        <div className="mt-2 flex items-center gap-2">
          <Button type="button" size="sm" aria-pressed={shot.makeup ?? false} disabled={disabled} onClick={() => onMakeup(!shot.makeup)}>
            {shot.makeup ? "Marked make-up" : "Mark make-up"}
          </Button>
          {shot.makeup_hint ? <span className="text-sm text-muted">More rounds than the stage needs. Was this one?</span> : null}
        </div>
      ) : null}
    </section>
  );
}
