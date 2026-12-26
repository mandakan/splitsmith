/**
 * The three steps from a dead end on the create page to the results PDF:
 * open the match on shootnscoreit.com, press the right button there, drop
 * the file here. The link opens in the user's own browser; Splitsmith never
 * requests that site. Spec 2026-12-26-results-pdf-guide-design.
 */
import { ExternalLink, FileUp, RotateCw } from "lucide-react";
import { useEffect, useId, useRef, useState, type ReactNode } from "react";

import { Button, inputClass } from "@/components/ui";
import {
  GUIDE_COPY,
  matchFromLink,
  NOT_AFFILIATED,
  resultsPageUrl,
  type GuideProblem,
  type SsiMatch,
} from "@/lib/resultsGuide";
import { cn } from "@/lib/utils";

interface Props {
  /** The dead end; null on Manual setup, where the steps are only help. */
  problem: GuideProblem | null;
  /** The picked match; without one the user can paste its link. */
  match: SsiMatch | null;
  /** Move focus to the heading: the user pressed a match and this replaced
   *  its shooters. A search keeps focus in the search field. */
  takeFocus?: boolean;
  onRetry?: () => void;
  /** Take the file; resolves to why it was refused, or null. Without it the
   *  page has its own import button and step 3 points there. */
  onFile?: (file: File) => Promise<string | null>;
  onManual?: () => void;
}

export function ResultsPdfGuide({ problem, match, takeFocus = false, onRetry, onFile, onManual }: Props) {
  const headingRef = useRef<HTMLHeadingElement | null>(null);
  const linkId = useId();
  const [link, setLink] = useState("");
  const pasted = matchFromLink(link);
  const target = match ?? pasted;
  const badLink = link.trim() !== "" && pasted === null;

  useEffect(() => {
    if (takeFocus) headingRef.current?.focus({ preventScroll: true });
  }, [takeFocus, problem?.kind, match?.id]);

  return (
    <div>
      {problem && (
        <div role={takeFocus ? undefined : "status"}>
          <h2 ref={headingRef} tabIndex={-1} className="text-base font-semibold text-ink outline-none">
            {GUIDE_COPY[problem.kind].title}
          </h2>
          <p className="mt-1 text-md text-muted">{GUIDE_COPY[problem.kind].line}</p>
        </div>
      )}
      {problem?.kind === "down" && onRetry && (
        <RetryButton key={problem.retryAfter ?? 0} seconds={problem.retryAfter ?? 0} onRetry={onRetry} />
      )}

      <ol className={cn("border-t border-rule", problem && "mt-4")}>
        <Step number={1}>
          <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
            <div>
              <p className="text-md text-ink">{target ? "Open the results page" : "Find the match's results page"}</p>
              <p className="text-sm text-muted">Sign in if asked.</p>
            </div>
            <Button asChild variant={onFile ? "primary" : "default"}>
              <a href={resultsPageUrl(target)} target="_blank" rel="noreferrer">
                Open on shootnscoreit.com
                <ExternalLink aria-hidden />
              </a>
            </Button>
          </div>
          {!match && (
            <div className="mt-3">
              <label htmlFor={linkId} className="text-sm text-muted">
                Paste the match's link from shootnscoreit.com to go straight there
              </label>
              <input
                id={linkId}
                type="url"
                value={link}
                onChange={(e) => setLink(e.target.value)}
                placeholder="https://shootnscoreit.com/event/22/12345/"
                aria-invalid={badLink}
                aria-describedby={badLink ? `${linkId}-error` : undefined}
                className={cn(inputClass, "mt-1")}
              />
              {badLink && (
                <p id={`${linkId}-error`} className="mt-1 text-sm text-destructive">
                  That is not a match link.
                </p>
              )}
            </div>
          )}
        </Step>
        <Step number={2}>
          <p className="text-md text-ink">
            Under &quot;Download *.pdf&quot;, press <b className="font-semibold">Division stage results</b>.
          </p>
        </Step>
        <Step number={3}>
          {onFile ? (
            <PdfDrop onFile={onFile} />
          ) : (
            <p className="text-md text-ink">
              Come back and press <b className="font-semibold">Import results PDF</b>.
            </p>
          )}
        </Step>
      </ol>

      <div className="mt-3 flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
        <p className="text-sm text-muted">{NOT_AFFILIATED}</p>
        {onManual && (
          <Button type="button" onClick={onManual}>
            Fill in by hand
          </Button>
        )}
      </div>
    </div>
  );
}

function Step({ number, children }: { number: number; children: ReactNode }) {
  return (
    <li className="flex gap-3 border-b border-rule py-3">
      <span aria-hidden className="numeral w-4 shrink-0 text-md text-muted">
        {number}
      </span>
      <div className="min-w-0 flex-1">{children}</div>
    </li>
  );
}

function RetryButton({ seconds, onRetry }: { seconds: number; onRetry: () => void }) {
  const [left, setLeft] = useState(seconds);
  useEffect(() => {
    if (left <= 0) return;
    const timer = window.setTimeout(() => setLeft(left - 1), 1000);
    return () => window.clearTimeout(timer);
  }, [left]);
  return (
    <Button type="button" className="mt-3" onClick={onRetry} disabled={left > 0}>
      <RotateCw aria-hidden />
      {left > 0 ? `Try again in ${left} s` : "Try again"}
    </Button>
  );
}

function PdfDrop({ onFile }: { onFile: (file: File) => Promise<string | null> }) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [over, setOver] = useState(false);
  const [reading, setReading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function take(file: File | undefined) {
    if (!file || reading) return;
    setReading(true);
    setError(null);
    // On success the page moves on and this unmounts.
    const refused = await onFile(file);
    setReading(false);
    setError(refused);
  }

  return (
    <>
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setOver(true);
        }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => {
          e.preventDefault();
          setOver(false);
          void take(e.dataTransfer.files[0]);
        }}
        disabled={reading}
        className={cn(
          "flex min-h-20 w-full items-center justify-center gap-2 rounded-lg border border-dashed px-4 py-5 text-md text-ink transition-colors",
          "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-led",
          over ? "border-ink bg-surface-3" : "border-rule-strong bg-surface-2 hover:bg-surface-3",
        )}
      >
        <FileUp aria-hidden className="size-4 shrink-0" />
        {reading ? "Reading..." : "Drop the PDF here, or choose a file"}
      </button>
      <input
        ref={inputRef}
        type="file"
        accept="application/pdf,.pdf"
        aria-label="Results PDF"
        className="hidden"
        onChange={(e) => {
          const file = e.target.files?.[0];
          // Cleared so picking the same file again fires a change.
          e.target.value = "";
          void take(file);
        }}
      />
      {error && (
        <p role="alert" className="mt-2 text-md text-destructive">
          {error}
        </p>
      )}
    </>
  );
}
