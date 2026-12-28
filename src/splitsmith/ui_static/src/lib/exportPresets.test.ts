/**
 * The preset half of the Export form (spec 2026-09-15 s1): what a
 * preset captures, what it never captures, and the last-used store.
 */
import { describe, expect, it } from "vitest";

import type { ExportPresetBody } from "@/lib/api";
import {
  applyBody,
  DEFAULT_EXPORT_SETTINGS,
  groupSummary,
  isDirty,
  lastMatchFormat,
  loadLastUsed,
  saveLastUsed,
  settingsToBody,
  startingPreset,
  type ExportSettings,
} from "@/lib/exportPresets";

const YOUTUBE: ExportPresetBody = {
  ...settingsToBody(DEFAULT_EXPORT_SETTINGS),
  output_format: "mp4",
  youtube_preset: true,
  padding_preset: "action",
  head_pad_seconds: 0.5,
  tail_pad_seconds: 1,
  title_page: true,
  title_division: false,
  closing_card: true,
  stage_card_style: "slate",
  summary_hold_seconds: 3,
  overlay: true,
};

class MemoryStorage {
  map = new Map<string, string>();
  getItem(k: string) {
    return this.map.get(k) ?? null;
  }
  setItem(k: string, v: string) {
    this.map.set(k, v);
  }
}

describe("settingsToBody / applyBody", () => {
  it("round-trips the defaults", () => {
    const body = settingsToBody(DEFAULT_EXPORT_SETTINGS);
    expect(settingsToBody(applyBody(DEFAULT_EXPORT_SETTINGS, body))).toEqual(body);
  });

  it("round-trips a full body", () => {
    expect(settingsToBody(applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE))).toEqual(YOUTUBE);
  });

  it("keeps the match-specific fields the body does not carry", () => {
    const s: ExportSettings = {
      ...DEFAULT_EXPORT_SETTINGS,
      renderOptions: { ...DEFAULT_EXPORT_SETTINGS.renderOptions, titleInfo: "Production Optics" },
      uploadOptions: { ...DEFAULT_EXPORT_SETTINGS.uploadOptions, publishAt: "2026-10-01T18:00" },
    };
    const applied = applyBody(s, YOUTUBE);
    expect(applied.renderOptions.titleInfo).toBe("Production Optics");
    expect(applied.uploadOptions.publishAt).toBe("2026-10-01T18:00");
    const stored = JSON.stringify(settingsToBody(s));
    expect(stored).not.toContain("Production Optics");
    expect(stored).not.toContain("2026-10-01");
  });
});

describe("summary styles", () => {
  it("round-trip, and a body stored before they shipped applies the built-in cards", () => {
    const styled = { ...DEFAULT_EXPORT_SETTINGS, summaryVariant: "finished", matchSummaryVariant: "tally" };
    const body = settingsToBody(styled);
    expect([body.summary_variant, body.match_summary_variant]).toEqual(["finished", "tally"]);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, body).summaryVariant).toBe("finished");
    const legacy: Partial<ExportPresetBody> = { ...body };
    delete legacy.summary_variant;
    delete legacy.match_summary_variant;
    const applied = applyBody(styled, legacy as ExportPresetBody);
    expect([applied.summaryVariant, applied.matchSummaryVariant]).toEqual(["default", "default"]);
  });
});

describe("title_division", () => {
  it("a body stored before the option shipped applies it on", () => {
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.title_division;
    const off = { ...DEFAULT_EXPORT_SETTINGS.renderOptions, titleDivision: false };
    const applied = applyBody({ ...DEFAULT_EXPORT_SETTINGS, renderOptions: off }, legacy as ExportPresetBody);
    expect(applied.renderOptions.titleDivision).toBe(true);
  });
});

describe("made_with", () => {
  it("is on by default, a body stored before it shipped applies it on, and off round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.renderOptions.madeWith).toBe(true);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.made_with;
    const off = { ...DEFAULT_EXPORT_SETTINGS.renderOptions, madeWith: false };
    const applied = applyBody({ ...DEFAULT_EXPORT_SETTINGS, renderOptions: off }, legacy as ExportPresetBody);
    expect(applied.renderOptions.madeWith).toBe(true);
    const offSettings = { ...DEFAULT_EXPORT_SETTINGS, renderOptions: off };
    expect(settingsToBody(offSettings).made_with).toBe(false);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(offSettings)).renderOptions.madeWith).toBe(false);
  });
});

describe("match_summary", () => {
  it("is off by default, a body stored before it shipped applies it off, and on round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.renderOptions.matchSummary).toBe(false);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.match_summary;
    delete legacy.match_summary_seconds;
    const applied = applyBody(DEFAULT_EXPORT_SETTINGS, legacy as ExportPresetBody);
    expect(applied.renderOptions.matchSummary).toBe(false);
    expect(applied.renderOptions.matchSummarySeconds).toBe(6);
    const on = {
      ...DEFAULT_EXPORT_SETTINGS,
      renderOptions: { ...DEFAULT_EXPORT_SETTINGS.renderOptions, matchSummary: true, matchSummarySeconds: 8 },
    };
    const back = applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(on)).renderOptions;
    expect([back.matchSummary, back.matchSummarySeconds]).toEqual([true, 8]);
  });
});

describe("account_brand", () => {
  it("is on by default, a body stored before it shipped applies it on, and off round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.renderOptions.accountBrand).toBe(true);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.account_brand;
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, legacy as ExportPresetBody).renderOptions.accountBrand).toBe(true);
    const off = {
      ...DEFAULT_EXPORT_SETTINGS,
      renderOptions: { ...DEFAULT_EXPORT_SETTINGS.renderOptions, accountBrand: false },
    };
    expect(settingsToBody(off).account_brand).toBe(false);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(off)).renderOptions.accountBrand).toBe(false);
  });
});

describe("logo_spots", () => {
  it("is Polished by default, a body stored before it shipped applies Polished, and a choice round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.renderOptions.logoSpots).toEqual(["summaries", "thumbnail", "wipe"]);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.logo_spots;
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, legacy as ExportPresetBody).renderOptions.logoSpots).toEqual([
      "summaries",
      "thumbnail",
      "wipe",
    ]);
    const cards = {
      ...DEFAULT_EXPORT_SETTINGS,
      renderOptions: { ...DEFAULT_EXPORT_SETTINGS.renderOptions, logoSpots: [] },
    };
    expect(settingsToBody(cards).logo_spots).toEqual([]);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(cards)).renderOptions.logoSpots).toEqual([]);
  });

  it("drops a spot a newer version saved", () => {
    const body = { ...settingsToBody(DEFAULT_EXPORT_SETTINGS), logo_spots: ["wipe", "hologram"] };
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, body as ExportPresetBody).renderOptions.logoSpots).toEqual(["wipe"]);
  });
});

describe("non-finite seconds", () => {
  it("a field being edited (NaN) is stored as its default, never as NaN", () => {
    const s: ExportSettings = { ...DEFAULT_EXPORT_SETTINGS, transitionSeconds: Number.NaN, headPad: Number.NaN };
    const body = settingsToBody(s);
    expect(body.transition_seconds).toBe(0.5);
    expect(body.head_pad_seconds).toBe(5);
    expect(Number.isFinite(body.transition_seconds)).toBe(true);
  });

  it("a stored body with null seconds (what JSON makes of NaN) applies as the default", () => {
    const stored = { ...settingsToBody(DEFAULT_EXPORT_SETTINGS), transition_seconds: null } as unknown as ExportPresetBody;
    const storage = new MemoryStorage();
    storage.setItem("splitsmith.export.lastUsed", JSON.stringify({ body: stored, presetId: null }));
    const last = loadLastUsed(storage)!;
    const s = applyBody(DEFAULT_EXPORT_SETTINGS, last.body);
    expect(s.transitionSeconds).toBe(0.5);
  });

  it("the summaries never throw on a blank field", () => {
    const blank: ExportSettings = { ...DEFAULT_EXPORT_SETTINGS, transitionKind: "zoom", transitionSeconds: Number.NaN, headPad: Number.NaN };
    expect(groupSummary(blank, "look", { secondaryCount: 0 })).toBe("zoom 0.5 s");
    const stung = { ...DEFAULT_EXPORT_SETTINGS, outputFormat: "mp4" as const, transitionKind: "sting:wipe" as const };
    expect(groupSummary(stung, "look", { secondaryCount: 0, kinds: ["sting:wipe"] })).toBe("sting:wipe 0.5 s");
    const wind = { ...stung, transitionKind: "vuwind" };
    expect(
      groupSummary(wind, "look", { secondaryCount: 0, kinds: ["vuwind"], transitionLabel: () => "Wind up" }),
    ).toBe("Wind up 0.5 s");
    expect(groupSummary(stung, "look", { secondaryCount: 0 })).toBe("No cards");
    expect(groupSummary(blank, "cut", { secondaryCount: 0 })).toBe("Full 5.0 / 5.0 s");
  });
});

describe("isDirty", () => {
  it("is false right after apply", () => {
    expect(isDirty(applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE), YOUTUBE)).toBe(false);
  });

  it("is false for a body stored before grades existed", () => {
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.grade;
    delete legacy.grade_strength;
    expect(isDirty(applyBody(DEFAULT_EXPORT_SETTINGS, legacy as ExportPresetBody), legacy as ExportPresetBody)).toBe(
      false,
    );
  });

  it("is true after a recurring field changes", () => {
    const s = applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE);
    expect(isDirty({ ...s, headPad: 2 }, YOUTUBE)).toBe(true);
    expect(isDirty({ ...s, includeOverlay: false }, YOUTUBE)).toBe(true);
    expect(isDirty({ ...s, uploadOptions: { ...s.uploadOptions, privacy: "public" } }, YOUTUBE)).toBe(true);
  });

  it("stays false after a match-specific field changes", () => {
    const s = applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE);
    expect(isDirty({ ...s, renderOptions: { ...s.renderOptions, titleInfo: "L3" } }, YOUTUBE)).toBe(false);
    expect(
      isDirty({ ...s, uploadOptions: { ...s.uploadOptions, publishAt: "2026-10-01T18:00" } }, YOUTUBE),
    ).toBe(false);
  });

  it("ignores schema_version and unknown keys on the stored body", () => {
    const stored = { ...YOUTUBE, schema_version: 1, laser_wipe: true } as ExportPresetBody;
    expect(isDirty(applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE), stored)).toBe(false);
  });
});

describe("groupSummary", () => {
  const ctx = { secondaryCount: 2 };

  it("names the output", () => {
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "output", ctx)).toBe("FCPXML · 2 cams");
    const yt = applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE);
    expect(groupSummary(yt, "output", ctx)).toBe("MP4 · YouTube preset · auto codec · 2 cams");
    expect(groupSummary({ ...yt, mode: "trims" }, "output", ctx)).toBe("Lossless trims");
    expect(groupSummary({ ...yt, mode: "compare", canvas: "hd" }, "output", ctx)).toBe("1080p");
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "output", { secondaryCount: 0 })).toBe("FCPXML");
  });

  it("names the cut", () => {
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "cut", ctx)).toBe("Full 5.0 / 5.0 s");
    expect(groupSummary({ ...DEFAULT_EXPORT_SETTINGS, paddingPreset: "custom", headPad: 2 }, "cut", ctx)).toBe(
      "Custom 2.0 / 5.0 s",
    );
  });

  it("names the look, with the transition where the format draws one", () => {
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "look", ctx)).toBe("No cards");
    expect(groupSummary(applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE), "look", ctx)).toBe(
      "title page · slate · summary 3 s · closing · overlay",
    );
    const zoom = { ...DEFAULT_EXPORT_SETTINGS, transitionKind: "zoom" as const, transitionSeconds: 0.5 };
    expect(groupSummary(zoom, "look", ctx)).toBe("zoom 0.5 s");
    // The single-shooter MP4 draws the xfade kinds since #1244, never the FCP effects;
    // the FCP 7 XML draws none.
    expect(groupSummary({ ...zoom, outputFormat: "mp4" }, "look", ctx)).toBe("No cards");
    expect(groupSummary({ ...zoom, transitionKind: "fade", outputFormat: "mp4" }, "look", { ...ctx, kinds: ["fade"] })).toBe(
      "fade 0.5 s",
    );
    // Without the catalog's kinds an xfade is not drawn (#1259).
    expect(groupSummary({ ...zoom, transitionKind: "fade", outputFormat: "mp4" }, "look", ctx)).toBe("No cards");
    expect(groupSummary({ ...zoom, outputFormat: "fcp7xml" }, "look", ctx)).toBe("No cards");
    // The grid draws the xfade kinds too (#1244); its summary names them.
    expect(groupSummary({ ...zoom, mode: "compare", transitionKind: "fade", transitionSeconds: 1 }, "look", { ...ctx, kinds: ["fade", "dissolve", "slideleft", "wipeleft"] })).toContain(
      "fade 1.0 s",
    );
  });
});

describe("the overlay style", () => {
  const ctx = { secondaryCount: 0 };
  const plate = {
    ...DEFAULT_EXPORT_SETTINGS,
    includeOverlay: true,
    overlayStyle: {
      variant: "plate",
      speedColors: false,
      classLabels: true,
      landing: false,
      reloadChip: true,
      stageBar: false,
      position: "top-right",
    },
  };

  it("round-trips through a preset and makes the form dirty when it changes", () => {
    const body = settingsToBody(plate);
    expect(body.overlay_variant).toBe("plate");
    expect(body.overlay_position).toBe("top-right");
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, body).overlayStyle).toEqual(plate.overlayStyle);
    expect(isDirty({ ...plate, overlayStyle: { ...plate.overlayStyle, landing: true } }, body)).toBe(true);
  });

  it("a preset saved before the two toggles existed loads them off", () => {
    const body = settingsToBody(plate) as unknown as Record<string, unknown>;
    delete body.overlay_reload_chip;
    delete body.overlay_stage_bar;
    const applied = applyBody(DEFAULT_EXPORT_SETTINGS, body as unknown as ExportPresetBody).overlayStyle;
    expect(applied.reloadChip).toBe(false);
    expect(applied.stageBar).toBe(false);
    expect(applied.variant).toBe("plate");
  });

  it("a body stored before styles shipped applies Classic", () => {
    const old = { ...YOUTUBE } as Record<string, unknown>;
    for (const k of ["overlay_variant", "overlay_speed_colors", "overlay_class_labels", "overlay_landing", "overlay_position"]) {
      delete old[k];
    }
    expect(applyBody(plate, old as unknown as ExportPresetBody).overlayStyle).toEqual(DEFAULT_EXPORT_SETTINGS.overlayStyle);
  });

  it("names the style in the look summary", () => {
    expect(groupSummary(plate, "look", ctx)).toBe("Plate overlay");
    expect(groupSummary({ ...plate, mode: "compare", gridOverlay: true }, "look", ctx)).toBe("overlay");
  });
});

describe("last-used", () => {
  it("round-trips the body and the active preset id", () => {
    const storage = new MemoryStorage();
    const s = applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE);
    saveLastUsed(storage, s, "builtin:youtube");
    expect(loadLastUsed(storage)).toEqual({ body: YOUTUBE, presetId: "builtin:youtube" });
  });

  it("returns null on a missing, broken or throwing store", () => {
    expect(loadLastUsed(new MemoryStorage())).toBeNull();
    const broken = new MemoryStorage();
    broken.setItem("splitsmith.export.lastUsed", "{nope");
    expect(loadLastUsed(broken)).toBeNull();
    const throwing = {
      getItem: () => {
        throw new Error("blocked");
      },
      setItem: () => {
        throw new Error("blocked");
      },
    };
    expect(loadLastUsed(throwing)).toBeNull();
    expect(() => saveLastUsed(throwing, DEFAULT_EXPORT_SETTINGS, null)).not.toThrow();
  });
});

describe("per-context last-used", () => {
  it("a desktop request and the page's own export remember apart", () => {
    const storage = new MemoryStorage();
    saveLastUsed(storage, DEFAULT_EXPORT_SETTINGS, "builtin:final-cut");
    expect(loadLastUsed(storage, "desktop")).toBeNull();
    saveLastUsed(storage, applyBody(DEFAULT_EXPORT_SETTINGS, YOUTUBE), "builtin:youtube", "desktop");
    expect(loadLastUsed(storage)?.presetId).toBe("builtin:final-cut");
    expect(loadLastUsed(storage, "desktop")).toEqual({ body: YOUTUBE, presetId: "builtin:youtube" });
  });
});

describe("startingPreset", () => {
  const row = (preset_id: string, body: ExportPresetBody) => ({ preset_id, body });
  const finalCut = row("builtin:final-cut", settingsToBody(DEFAULT_EXPORT_SETTINGS));
  const youtube = row("builtin:youtube", YOUTUBE);
  const ownMp4 = row("p1", { ...settingsToBody(DEFAULT_EXPORT_SETTINGS), output_format: "mp4" });
  const ownFcp7 = row("p2", { ...settingsToBody(DEFAULT_EXPORT_SETTINGS), output_format: "fcp7xml" });

  it("a first export starts on the YouTube video", () => {
    expect(startingPreset([finalCut, youtube], "own", null)).toBe(youtube);
    expect(startingPreset([finalCut], "own", null)).toBe(finalCut);
    expect(startingPreset([], "own", null)).toBeNull();
  });

  it("otherwise follows the newest match export's format", () => {
    expect(startingPreset([finalCut, youtube], "own", "mp4")).toBe(youtube);
    expect(startingPreset([finalCut, youtube], "own", "fcpxml")).toBe(finalCut);
    expect(startingPreset([finalCut, youtube, ownFcp7], "own", "fcp7xml")).toBe(ownFcp7);
    // No preset writes FCP 7: the first timeline preset, still not the video.
    expect(startingPreset([finalCut, youtube], "own", "fcp7xml")).toBe(finalCut);
  });

  it("a desktop request starts on the YouTube video, never on a bundle it cannot render", () => {
    expect(startingPreset([finalCut, youtube, ownMp4], "desktop", "fcpxml")).toBe(youtube);
    expect(startingPreset([finalCut, ownMp4], "desktop")).toBe(ownMp4);
    expect(startingPreset([finalCut], "desktop")).toBeNull();
  });
});

describe("lastMatchFormat after a highlight reel", () => {
  it("looks past the reel's run to the last match export", () => {
    const runs = [
      { kind: "match", formats: ["highlight_reel"] },
      { kind: "match", formats: ["fcpxml"] },
    ];
    expect(lastMatchFormat(runs)).toBe("fcpxml");
  });
});

describe("lastMatchFormat", () => {
  it("reads the newest match run and skips per-stage runs", () => {
    expect(lastMatchFormat([])).toBeNull();
    expect(
      lastMatchFormat([
        { kind: "stage", formats: ["trim", "fcpxml"] },
        { kind: "match", formats: ["mp4", "youtube-sidecar"] },
        { kind: "match", formats: ["fcpxml"] },
      ]),
    ).toBe("mp4");
    expect(lastMatchFormat([{ kind: "stage", formats: ["fcpxml"] }])).toBeNull();
  });
});

describe("breakdown", () => {
  it("is on by default, a body stored before it shipped applies it on, and off round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.useBreakdown).toBe(true);
    expect(settingsToBody(DEFAULT_EXPORT_SETTINGS).breakdown).toBe(true);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.breakdown;
    const off = { ...DEFAULT_EXPORT_SETTINGS, useBreakdown: false };
    expect(applyBody(off, legacy as ExportPresetBody).useBreakdown).toBe(true);
    expect(settingsToBody(off).breakdown).toBe(false);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(off)).useBreakdown).toBe(false);
  });
});

describe("look_sounds", () => {
  it("is on by default, a body stored before it shipped applies it on, and off round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.renderOptions.lookSounds).toBe(true);
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.look_sounds;
    const off = { ...DEFAULT_EXPORT_SETTINGS.renderOptions, lookSounds: false };
    const applied = applyBody({ ...DEFAULT_EXPORT_SETTINGS, renderOptions: off }, legacy as ExportPresetBody);
    expect(applied.renderOptions.lookSounds).toBe(true);
    const offSettings = { ...DEFAULT_EXPORT_SETTINGS, renderOptions: off };
    expect(settingsToBody(offSettings).look_sounds).toBe(false);
    expect(applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(offSettings)).renderOptions.lookSounds).toBe(false);
  });
});

describe("grade", () => {
  it("is the Look's own by default, a body stored before it shipped applies that, and a choice round-trips", () => {
    expect(DEFAULT_EXPORT_SETTINGS.grade).toBe("look");
    expect(DEFAULT_EXPORT_SETTINGS.gradeStrength).toBeNull();
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.grade;
    delete legacy.grade_strength;
    const chosen = { ...DEFAULT_EXPORT_SETTINGS, grade: "preset:noir", gradeStrength: 0.4 };
    expect(applyBody(chosen, legacy as ExportPresetBody).grade).toBe("look");
    const back = applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(chosen));
    expect([back.grade, back.gradeStrength]).toEqual(["preset:noir", 0.4]);
  });
});

describe("music", () => {
  it("starts at its own level and low, a body stored before it shipped is not dirty, and a choice round-trips", () => {
    const legacy: Partial<ExportPresetBody> = { ...YOUTUBE };
    delete legacy.music_volume_db;
    delete legacy.music_during_stages;
    const chosen = { ...DEFAULT_EXPORT_SETTINGS, musicVolumeDb: -4, musicDuringStages: "silent" as const };
    const applied = applyBody(chosen, legacy as ExportPresetBody);
    expect([applied.musicVolumeDb, applied.musicDuringStages]).toEqual([0, "low"]);
    expect(isDirty(applied, legacy as ExportPresetBody)).toBe(false);
    const back = applyBody(DEFAULT_EXPORT_SETTINGS, settingsToBody(chosen));
    expect([back.musicVolumeDb, back.musicDuringStages]).toEqual([-4, "silent"]);
    expect(isDirty(chosen, settingsToBody(DEFAULT_EXPORT_SETTINGS))).toBe(true);
  });

  it("says the track and what it does during the stages while folded", () => {
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "music", { secondaryCount: 0 })).toBe("None");
    expect(groupSummary(DEFAULT_EXPORT_SETTINGS, "music", { secondaryCount: 0, track: "Night drive" })).toBe(
      "Night drive, low during stages",
    );
  });
});
