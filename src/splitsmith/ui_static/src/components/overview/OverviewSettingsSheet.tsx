/**
 * OverviewSettingsSheet -- the local install's settings that used to sit
 * on the Overview as rows: hosted sync for this match and the head camera
 * audio model. They are settings, not news, so they live behind the
 * header's Settings button; sync trouble still reaches the page through
 * the notice slot (`lib/overview.syncNotice`).
 */
import { DetectionModelCard } from "@/components/match/DetectionModelCard";
import { SyncCard } from "@/components/match/SyncCard";
import { Sheet } from "@/components/ui/Sheet";
import type { Job } from "@/lib/api";

export function OverviewSettingsSheet({
  open,
  onClose,
  jobs,
  matchId,
}: {
  open: boolean;
  onClose: () => void;
  jobs: Job[];
  matchId?: string;
}) {
  return (
    <Sheet open={open} onClose={onClose} label="Settings">
      <div className="border-b border-rule px-4 py-3">
        <h2 className="text-md font-medium text-ink">Settings</h2>
      </div>
      <div className="overflow-y-auto px-4 py-4">
        <SyncCard jobs={jobs} matchId={matchId} />
        <DetectionModelCard />
      </div>
    </Sheet>
  );
}
