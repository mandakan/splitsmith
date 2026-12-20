/**
 * The competitors of an imported results report, as rows to tick: the
 * create page's "which shooters join this match". Search narrows the rows;
 * the count is always of the whole report.
 */
import { useMemo, useState } from "react";

import { Label, inputClass } from "@/components/ui";
import type { ReportCompetitor } from "@/lib/api";
import { filterCompetitors } from "@/lib/resultsImport";

interface Props {
  /** In display order (``orderCompetitors``). */
  competitors: readonly ReportCompetitor[];
  picked: ReadonlySet<number>;
  onToggle: (number: number) => void;
}

export function ImportedShooterList({ competitors, picked, onToggle }: Props) {
  const [query, setQuery] = useState("");
  const shown = useMemo(() => filterCompetitors(competitors, query), [competitors, query]);
  return (
    <div className="overflow-hidden rounded-lg border border-rule bg-surface-3">
      <div className="flex items-center gap-3 border-b border-rule px-3.5 py-2.5">
        <input
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search name or division"
          aria-label="Search shooters"
          className={inputClass}
        />
        <Label className="shrink-0 whitespace-nowrap">
          <span className="numeral">{picked.size}</span> of <span className="numeral">{competitors.length}</span>
        </Label>
      </div>
      <ul className="max-h-80 overflow-y-auto">
        {shown.map((c) => (
          <li key={c.number} className="border-b border-rule last:border-b-0">
            <label className="flex cursor-pointer items-center gap-3 px-3.5 py-2 hover:bg-surface-2">
              <input
                type="checkbox"
                checked={picked.has(c.number)}
                onChange={() => onToggle(c.number)}
                className="size-4 accent-[var(--color-led)]"
              />
              <span className="min-w-0 flex-1 truncate text-md text-ink">
                <span className="numeral text-subtle">{c.number}.</span> {c.name}
              </span>
              <span className="shrink-0 text-sm text-muted">{c.division}</span>
            </label>
          </li>
        ))}
        {shown.length === 0 && <li className="px-3.5 py-3 text-sm text-muted">No shooter matches the search.</li>}
      </ul>
    </div>
  );
}
