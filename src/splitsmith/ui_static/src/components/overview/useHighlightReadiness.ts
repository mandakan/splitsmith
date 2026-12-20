import { useEffect, useState } from "react";

import { type HighlightReadiness, api } from "@/lib/api";

/** The reel's readiness for one shooter; null while loading, on error, or
 *  with no shooter. `version` is anything that changes when a stage's state
 *  may have: it re-reads. */
export function useHighlightReadiness(slug: string | null, version: unknown): HighlightReadiness | null {
  const [readiness, setReadiness] = useState<HighlightReadiness | null>(null);

  useEffect(() => {
    if (slug == null) {
      setReadiness(null);
      return;
    }
    let live = true;
    api
      .getHighlights(slug)
      .then((r) => {
        if (live) setReadiness(r);
      })
      .catch(() => {
        if (live) setReadiness(null);
      });
    return () => {
      live = false;
    };
  }, [slug, version]);

  return readiness;
}
