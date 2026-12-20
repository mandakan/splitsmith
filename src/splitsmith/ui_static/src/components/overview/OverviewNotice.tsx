/**
 * OverviewNotice -- the page's one notice slot. `lib/overview.overviewNotice`
 * picks which notice (if any); this maps it to the page. Never render a
 * second notice beside it.
 */
import { Link } from "react-router-dom";

import { Button } from "@/components/ui/button";
import type { HighlightReadiness } from "@/lib/api";
import type { OverviewNotice as Notice } from "@/lib/overview";

import { HighlightReelCard } from "./HighlightReelCard";

const BOX = "mb-4 flex flex-wrap items-center gap-3 rounded-[10px] border border-rule bg-surface px-4 py-3";

export function OverviewNotice({
  notice,
  href,
  reelSlug,
  readiness,
  onOpenSettings,
}: {
  notice: Notice | null;
  href: (...segments: string[]) => string;
  reelSlug: string | null;
  readiness: HighlightReadiness | null;
  onOpenSettings: () => void;
}) {
  if (notice == null) return null;
  switch (notice.kind) {
    case "error":
      return (
        <p role="alert" className="mb-3 text-sm text-led-text">
          {notice.text}
        </p>
      );
    case "stage_details":
      return (
        <section aria-label="Stage details" className={BOX}>
          <div className="min-w-0 flex-1">
            <p className="text-md font-medium text-ink">{notice.title}</p>
            <p className="mt-1 text-sm text-ink-2">
              Trimming needs each stage&apos;s time. The shooting order places clips when camera clocks are off.
            </p>
          </div>
          <Button asChild>
            <Link to={href("stage-details", notice.slug)}>Fill in for {notice.name}</Link>
          </Button>
        </section>
      );
    case "sync":
      return (
        <section aria-label="Hosted sync" className={BOX}>
          <p className="min-w-0 flex-1 text-md text-ink">{notice.text}</p>
          <Button type="button" onClick={onOpenSettings}>
            Sync settings
          </Button>
        </section>
      );
    case "reel":
      return reelSlug ? <HighlightReelCard slug={reelSlug} href={href} readiness={readiness} /> : null;
  }
}
