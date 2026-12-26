/**
 * The Pages Function behind https://splitsmith.app/download/<file>, the
 * README's download links. Tested here for the same reason as the update
 * feed: functions/ has no test runner.
 */
import { afterEach, describe, expect, it, vi } from "vitest";

// @ts-expect-error plain JS module without types
import { onRequestGet, onRequestHead, pickDownload } from "../../functions/download/[file].js";

const PAGE = "https://github.com/mandakan/splitsmith/releases";
const names = (v: string) => [
  "SHA256SUMS",
  `Splitsmith-${v}-arm64.dmg.sha256`,
  `Splitsmith-${v}-arm64.dmg`,
  `Splitsmith-${v}-win-x64.zip`,
  `Splitsmith-Setup-${v}-x64.exe`,
  `Splitsmith-${v}-x86_64.AppImage`,
  `splitsmith-desktop_${v}_amd64.deb`,
];
const file = (v: string, name: string) => `${PAGE}/download/v${v}/${name}`;
const rel = (v: string, assets = names(v)) => ({
  tag_name: `v${v}`,
  html_url: `${PAGE}/tag/v${v}`,
  draft: false,
  prerelease: false,
  assets: assets.map((name) => ({ name, browser_download_url: file(v, name) })),
});

afterEach(() => vi.unstubAllGlobals());

describe("pickDownload", () => {
  it.each([
    ["mac", "Splitsmith-0.92.0-arm64.dmg"],
    ["windows", "Splitsmith-Setup-0.92.0-x64.exe"],
    ["ubuntu", "splitsmith-desktop_0.92.0_amd64.deb"],
    ["linux", "Splitsmith-0.92.0-x86_64.AppImage"],
  ])("gives %s its installer from the newest release", (kind, name) => {
    expect(pickDownload([rel("0.91.0"), rel("0.92.0")], kind)).toBe(file("0.92.0", name));
  });

  it("keeps the last release with a DMG until the new one has its own", () => {
    const fresh = rel("0.93.0", names("0.93.0").filter((n) => !n.includes(".dmg")));
    expect(pickDownload([fresh, rel("0.92.0")], "mac")).toBe(file("0.92.0", "Splitsmith-0.92.0-arm64.dmg"));
    expect(pickDownload([fresh, rel("0.92.0")], "windows")).toBe(file("0.93.0", "Splitsmith-Setup-0.93.0-x64.exe"));
  });
});

describe("onRequestGet", () => {
  const get = async (kind: string) => {
    const res = await onRequestGet({ params: { file: kind } });
    return [res.status, res.headers.get("location")];
  };

  it("redirects to the file", async () => {
    vi.stubGlobal("fetch", async () => Response.json([rel("0.92.0")]));
    expect(await get("mac")).toEqual([302, file("0.92.0", "Splitsmith-0.92.0-arm64.dmg")]);
  });

  it("answers HEAD the same way", async () => {
    vi.stubGlobal("fetch", async () => Response.json([rel("0.92.0")]));
    const res = await onRequestHead({ params: { file: "mac" } });
    expect([res.status, res.headers.get("location")]).toEqual([302, file("0.92.0", "Splitsmith-0.92.0-arm64.dmg")]);
  });

  it("falls back to the releases page", async () => {
    vi.stubGlobal("fetch", async () => new Response("rate limited", { status: 403 }));
    expect(await get("mac")).toEqual([302, PAGE]);
    vi.stubGlobal("fetch", async () => {
      throw new Error("offline");
    });
    expect(await get("windows")).toEqual([302, PAGE]);
    expect(await get("toString")).toEqual([302, PAGE]);
  });
});
