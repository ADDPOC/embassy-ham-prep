// Update helpers with no Electron dependency, so they can be tested with plain Node.
const REPO = "ADDPOC/embassy-ham-prep";
const LATEST_URL = `https://api.github.com/repos/${REPO}/releases/latest`;

// "v1.10.0" > "1.9.3" -> 1 ; equal -> 0 ; older -> -1
function compareVersions(a, b) {
  const pa = String(a).replace(/^v/i, "").split(".").map((n) => parseInt(n, 10) || 0);
  const pb = String(b).replace(/^v/i, "").split(".").map((n) => parseInt(n, 10) || 0);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
    const d = (pa[i] || 0) - (pb[i] || 0);
    if (d) return d > 0 ? 1 : -1;
  }
  return 0;
}

// Only ever download installers published on this repository's Releases page.
function isTrustedAssetUrl(url) {
  try {
    const u = new URL(url);
    return u.protocol === "https:" && u.hostname === "github.com" &&
      u.pathname.startsWith(`/${REPO}/releases/download/`) && /\.exe$/i.test(u.pathname);
  } catch (e) {
    return false;
  }
}

// Turn the GitHub "latest release" answer into what the app needs.
function readRelease(release, currentVersion) {
  const latest = String(release.tag_name || "").replace(/^v/i, "");
  const asset = (release.assets || []).find((a) => /^Embassy-Ham-License-Prep-Setup-.*\.exe$/i.test(a.name) && isTrustedAssetUrl(a.browser_download_url));
  return {
    current: currentVersion,
    latest,
    newer: !!latest && compareVersions(latest, currentVersion) > 0 && !!asset,
    page: release.html_url || `https://github.com/${REPO}/releases/latest`,
    asset: asset ? { name: asset.name, url: asset.browser_download_url, size: asset.size } : null,
  };
}

module.exports = { REPO, LATEST_URL, compareVersions, isTrustedAssetUrl, readRelease };
