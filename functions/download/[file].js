// GET /download/{mac,windows,ubuntu,linux}
//
// The README's download links: a redirect to the newest app file for one
// kind of computer, so a visitor never has to choose between the files on a
// release page. Which release counts is the update feed's rule (pickLatest).
// When GitHub cannot be read, or nothing fits, the visitor gets the releases
// page instead of an error.
import { CACHE_SECONDS, RELEASES, pickLatest } from "../desktop/latest.json.js";

const RELEASES_PAGE = "https://github.com/mandakan/splitsmith/releases";

const FILES = {
  mac: { platform: "mac", asset: /^Splitsmith-.*-arm64\.dmg$/ },
  windows: { platform: "win32", asset: /^Splitsmith-Setup-.*\.exe$/ },
  ubuntu: { platform: "linux", asset: /^splitsmith-desktop_.*_amd64\.deb$/ },
  linux: { platform: "linux", asset: /^Splitsmith-.*\.AppImage$/ },
};

export function pickDownload(releases, file) {
  const { platform, asset } = FILES[file];
  const latest = pickLatest(releases, platform);
  if (!latest) return null;
  const release = releases.find((r) => r.html_url === latest.url);
  const found = (release.assets || []).find((a) => asset.test(a.name || ""));
  return found ? found.browser_download_url : null;
}

function redirect(location, cacheSeconds) {
  const cache = cacheSeconds ? `public, max-age=${cacheSeconds}` : "no-store";
  return new Response(null, { status: 302, headers: { location, "cache-control": cache } });
}

export async function onRequestGet({ params }) {
  if (!Object.hasOwn(FILES, params.file)) return redirect(RELEASES_PAGE, 0);
  try {
    const res = await fetch(RELEASES, {
      headers: { accept: "application/vnd.github+json", "user-agent": "splitsmith-update-feed" },
      cf: { cacheTtl: CACHE_SECONDS, cacheEverything: true },
    });
    const releases = res.ok ? await res.json() : [];
    const url = pickDownload(Array.isArray(releases) ? releases : [], params.file);
    return url ? redirect(url, CACHE_SECONDS) : redirect(RELEASES_PAGE, 0);
  } catch {
    return redirect(RELEASES_PAGE, 0);
  }
}

// Some download managers and link checkers ask with HEAD first. Without this,
// Pages answers them with the home page.
export const onRequestHead = onRequestGet;
