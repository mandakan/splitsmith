/**
 * The sync line for Overview's notice slot, local installs only. Reads
 * status once, again whenever a job settles (`version`), and again when
 * the Settings sheet closes; `lib/overview.syncNotice` words it.
 */
import { useEffect, useState } from "react";

import { api, type AutoSyncStatus, type SyncStatusResponse } from "@/lib/api";
import { syncNotice } from "@/lib/overview";

export function useSyncNotice(enabled: boolean, version: unknown): string | null {
  const [state, setState] = useState<{ status: SyncStatusResponse; auto: AutoSyncStatus | null } | null>(null);

  useEffect(() => {
    if (!enabled) {
      setState(null);
      return;
    }
    let live = true;
    Promise.all([api.getSyncStatus(), api.getAutoSync().catch(() => null)])
      .then(([status, auto]) => {
        if (live) setState({ status, auto });
      })
      .catch(() => {
        if (live) setState(null);
      });
    return () => {
      live = false;
    };
  }, [enabled, version]);

  return state ? syncNotice(state.status, state.auto) : null;
}
