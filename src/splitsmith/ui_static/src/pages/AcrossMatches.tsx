/**
 * Time across matches: one shooter, every stage they have checked. Per
 * interval type the level of their best quarter and the seconds slower ones
 * took beyond it, most lost first; the slowest of a type with a link to the
 * shot in Breakdown; the medians match by match. Account level, both modes.
 */
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { Chip } from "@/components/ui/Chip";
import { Table, Td, Th, Tr } from "@/components/ui/DataTable";
import { Label } from "@/components/ui/Label";
import { PageHeader } from "@/components/ui/PageHeader";
import { Segmented } from "@/components/ui/Segmented";
import { ApiError, api, type ShooterTime } from "@/lib/api";
import {
  classLabel,
  classTick,
  emptyReason,
  level,
  newestFirst,
  slowHref,
  timeSummary,
  total,
  type ClassTime,
} from "@/lib/acrossMatches";
import { formatMatchDate } from "@/lib/matches";
import { matchHref } from "@/lib/matchHref";

const link = "text-ink underline decoration-rule-strong underline-offset-4 hover:decoration-ink";
/** A column a phone has no room for. */
const wide = "max-sm:hidden";

function Types({ classes }: { classes: ClassTime[] }) {
  return (
    <section className="flex flex-col gap-2">
      <p className="max-w-[70ch] text-md text-ink-2">
        The best quarter of each type is the good level. Time lost is what the slower ones took beyond it, in seconds.
        {classes.some((c) => c.stage_dependent)
          ? " Movement, reloads and activations also depend on the stage."
          : null}
      </p>
      <Table>
        <thead>
          <tr>
            <Th>Type</Th>
            <Th align="right">Time lost</Th>
            <Th align="right">Per stage</Th>
            <Th align="right">Good level</Th>
            <Th align="right" className={wide}>
              Median
            </Th>
            <Th align="right" className={wide}>
              Count
            </Th>
          </tr>
        </thead>
        <tbody>
          {classes.map((c) => (
            <Tr key={c.interval_class}>
              <Td>
                <Chip tick={classTick(c)}>{classLabel(c)}</Chip>
              </Td>
              <Td kind="num">{total(c.lost_s)}</Td>
              <Td kind="num">{level(c.lost_per_stage_s)}</Td>
              <Td kind="num">{level(c.good_s)}</Td>
              <Td kind="num" className={wide}>
                {level(c.median_s)}
              </Td>
              <Td kind="num" className={wide}>
                {c.count}
              </Td>
            </Tr>
          ))}
        </tbody>
      </Table>
    </section>
  );
}

function Slowest({ classes }: { classes: ClassTime[] }) {
  const [picked, setPicked] = useState(classes[0].interval_class);
  const shown = classes.find((c) => c.interval_class === picked) ?? classes[0];
  return (
    <section className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <Label>Slowest</Label>
        <Segmented
          label="Interval type"
          value={shown.interval_class}
          options={classes.map((c) => ({ value: c.interval_class, label: classLabel(c), tick: classTick(c) }))}
          onChange={setPicked}
        />
      </div>
      <Table>
        <thead>
          <tr>
            <Th>Shot</Th>
            <Th>Match</Th>
            <Th align="right">Seconds</Th>
          </tr>
        </thead>
        <tbody>
          {shown.slowest.map((row) => {
            const href = slowHref(row);
            const where = `Stage ${row.stage_number} ${row.stage_name}, shot ${row.shot_number}`;
            return (
              <Tr key={`${row.match_id}-${row.stage_number}-${row.shot_number}`}>
                <Td>
                  {href ? (
                    <Link to={href} className={link}>
                      {where}
                    </Link>
                  ) : (
                    where
                  )}
                </Td>
                <Td>{row.match_name}</Td>
                <Td kind="num">{level(row.seconds)}</Td>
              </Tr>
            );
          })}
        </tbody>
      </Table>
    </section>
  );
}

function Matches({ time }: { time: ShooterTime }) {
  return (
    <section className="flex flex-col gap-2">
      <Label>Median by match</Label>
      <Table>
        <thead>
          <tr>
            <Th>Match</Th>
            <Th align="right" className={wide}>
              Stages
            </Th>
            <Th align="right">Draw</Th>
            <Th align="right">Fire</Th>
            <Th align="right">Transition</Th>
          </tr>
        </thead>
        <tbody>
          {newestFirst(time.matches).map((m) => (
            <Tr key={`${m.match_id}-${m.slug}-${m.match_name}`}>
              <Td>
                {m.match_id ? (
                  <Link to={matchHref(m.match_id, "coach", m.slug)} className={link}>
                    {m.match_name}
                  </Link>
                ) : (
                  m.match_name
                )}
                {m.match_date ? <div className="text-sm text-muted">{formatMatchDate(m.match_date)}</div> : null}
              </Td>
              <Td kind="num" className={wide}>
                {m.stage_count}
              </Td>
              <Td kind="num">{level(m.draw_s)}</Td>
              <Td kind="num">{level(m.split_s)}</Td>
              <Td kind="num">{level(m.transition_s)}</Td>
            </Tr>
          ))}
        </tbody>
      </Table>
    </section>
  );
}

export function AcrossMatches() {
  const { shooterId } = useParams();
  const wanted = shooterId && /^\d+$/.test(shooterId) ? Number(shooterId) : null;
  const [time, setTime] = useState<ShooterTime | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let alive = true;
    setTime(null);
    setError(null);
    api
      .getShooterTime(wanted)
      .then((t) => {
        if (alive) setTime(t);
      })
      .catch((e: unknown) => {
        if (alive) setError(e instanceof ApiError ? e.message : "Could not read your matches.");
      });
    return () => {
      alive = false;
    };
  }, [wanted]);

  const empty = time ? emptyReason(time) : null;
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-6 px-7 py-5">
      <PageHeader
        title="Time across matches"
        sub={time ? timeSummary(time) : error ? null : "Loading..."}
        back={{ label: "Shooters", to: "/shooters" }}
        className="mb-0"
      />
      {error ? <p className="text-sm text-led-text">{error}</p> : null}
      {empty === "who" ? (
        <p className="text-md text-muted">
          Choose who you are on the{" "}
          <Link to="/you" className={link}>
            You
          </Link>{" "}
          page first.
        </p>
      ) : null}
      {empty === "stages" ? (
        <p className="text-md text-muted">No checked stages yet. Save or accept a stage&apos;s shots in Audit.</p>
      ) : null}
      {empty === "few" ? <p className="text-md text-muted">Too few shots so far. Check more stages in Audit.</p> : null}
      {time && time.classes.length > 0 ? (
        <>
          <Types classes={time.classes} />
          <Slowest key={time.shooter_id} classes={time.classes} />
        </>
      ) : null}
      {time && time.matches.length > 0 ? <Matches time={time} /> : null}
    </div>
  );
}

export default AcrossMatches;
