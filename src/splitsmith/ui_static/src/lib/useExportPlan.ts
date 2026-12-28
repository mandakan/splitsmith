/**
 * The plan of the export the page asks for (``POST .../export/plan``), kept in
 * step with its settings. The last plan stays while a new one is fetched.
 */
import { useEffect, useState } from "react";

import { api, type ExportPlan, type MatchExportRequestPayload } from "./api";

const SETTLE_MS = 200;

export interface PlanState {
  plan: ExportPlan | null;
  /** The plan is of the body as it is now. */
  fresh: boolean;
  failed: boolean;
}

export function useExportPlan(slug: string, body: MatchExportRequestPayload): PlanState {
  const key = JSON.stringify([slug, body]);
  const [held, setHeld] = useState<{ key: string; plan: ExportPlan | null; failed: boolean }>({
    key: "",
    plan: null,
    failed: false,
  });
  useEffect(() => {
    let stale = false;
    const [forSlug, payload] = JSON.parse(key) as [string, MatchExportRequestPayload];
    const timer = setTimeout(() => {
      api
        .planExport(forSlug, payload)
        .then((plan) => {
          if (!stale) setHeld({ key, plan, failed: false });
        })
        .catch(() => {
          if (!stale) setHeld({ key, plan: null, failed: true });
        });
    }, SETTLE_MS);
    return () => {
      stale = true;
      clearTimeout(timer);
    };
  }, [key]);
  return { plan: held.plan, fresh: held.key === key && !held.failed, failed: held.key === key && held.failed };
}
