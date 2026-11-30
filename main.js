// Embassy Ham License Prep: desktop app shell.
// Shows app/index.html in a window. Works fully offline.
const { app, BrowserWindow, ipcMain, shell, dialog, Menu, net } = require("electron");
const path = require("path");
const fs = require("fs");
const { spawn } = require("child_process");
const { LATEST_URL, readRelease, isTrustedAssetUrl } = require("./update");

const APP_DIR = path.join(__dirname, "app");
const PDF_FILES = ["ham-prep-tech.pdf", "ham-prep-general.pdf", "ham-prep-extra.pdf", "ham-prep-cheat-sheet.pdf"];

// Only our own PDFs, never a path the page makes up.
function pdfPath(name) {
  if (!PDF_FILES.includes(name)) return null;
  return path.join(APP_DIR, name);
}

// Inside the installed app the PDFs sit in a read-only archive, so copy one
// to a normal temp file before handing it to the PDF viewer.
function tempCopy(name) {
  const src = pdfPath(name);
  if (!src) return null;
  const dir = path.join(app.getPath("temp"), "Embassy Ham License Prep");
  fs.mkdirSync(dir, { recursive: true });
  const dest = path.join(dir, name);
  fs.writeFileSync(dest, fs.readFileSync(src));
  return dest;
}

function isExternal(url) {
  return /^https?:\/\//i.test(url);
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1000,
    height: 860,
    minWidth: 380,
    minHeight: 500,
    title: "Embassy Ham License Prep",
    icon: path.join(__dirname, "assets", "icon.ico"),
    backgroundColor: "#eef3f4",
    autoHideMenuBar: true,
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  });

  // Study links open in the normal web browser, not inside the app.
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (isExternal(url)) shell.openExternal(url);
    return { action: "deny" };
  });
  win.webContents.on("will-navigate", (e, url) => {
    if (isExternal(url)) {
      e.preventDefault();
      shell.openExternal(url);
    }
  });

  win.loadFile(path.join(APP_DIR, "index.html"));
}

ipcMain.handle("open-pdf", async (_e, name) => {
  const file = tempCopy(name);
  if (!file) return false;
  const err = await shell.openPath(file);
  return err === "";
});

ipcMain.handle("save-pdf", async (e, name) => {
  const src = pdfPath(name);
  if (!src) return null;
  const win = BrowserWindow.fromWebContents(e.sender);
  const { canceled, filePath } = await dialog.showSaveDialog(win, {
    title: "Save PDF",
    defaultPath: path.join(app.getPath("downloads"), name),
    filters: [{ name: "PDF", extensions: ["pdf"] }],
  });
  if (canceled || !filePath) return null;
  fs.writeFileSync(filePath, fs.readFileSync(src));
  return filePath;
});

// ---------- Updates: check GitHub Releases, download the new Setup file, run it ----------
let lastCheck = null;
let downloading = false;

ipcMain.handle("app-version", () => app.getVersion());

ipcMain.handle("check-update", async () => {
  try {
    const r = await net.fetch(LATEST_URL, { headers: { "Accept": "application/vnd.github+json", "User-Agent": "Embassy-Ham-License-Prep" } });
    if (!r.ok) return { error: r.status === 404 ? "No published updates found yet." : `GitHub answered ${r.status}. Try again later.` };
    lastCheck = readRelease(await r.json(), app.getVersion());
    return lastCheck;
  } catch (e) {
    return { error: "Couldn't reach GitHub. Check your internet connection." };
  }
});

ipcMain.handle("install-update", async (e) => {
  if (downloading) return { error: "Already downloading." };
  if (!lastCheck || !lastCheck.newer || !lastCheck.asset || !isTrustedAssetUrl(lastCheck.asset.url)) return { error: "Check for updates first." };
  downloading = true;
  const send = (pct) => { if (!e.sender.isDestroyed()) e.sender.send("update-progress", pct); };
  const dir = path.join(app.getPath("temp"), "Embassy Ham License Prep");
  fs.mkdirSync(dir, { recursive: true });
  const file = path.join(dir, lastCheck.asset.name);
  try {
    const r = await net.fetch(lastCheck.asset.url, { headers: { "User-Agent": "Embassy-Ham-License-Prep" } });
    if (!r.ok || !r.body) throw new Error("download failed: " + r.status);
    const total = lastCheck.asset.size || Number(r.headers.get("content-length")) || 0;
    const out = fs.createWriteStream(file);
    const reader = r.body.getReader();
    let got = 0, lastPct = -1;
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      got += value.length;
      if (!out.write(Buffer.from(value))) await new Promise((res) => out.once("drain", res));
      const pct = total ? Math.floor((got / total) * 100) : 0;
      if (pct !== lastPct) { lastPct = pct; send(pct); }
    }
    await new Promise((res, rej) => { out.end(res); out.on("error", rej); });
    if (total && fs.statSync(file).size !== total) throw new Error("incomplete download");
    // The Setup file installs over this copy and reopens the app. Quit so it can replace our files.
    spawn(file, [], { detached: true, stdio: "ignore" }).unref();
    setTimeout(() => app.quit(), 800);
    return { ok: true };
  } catch (err) {
    downloading = false;
    try { fs.unlinkSync(file); } catch (_) {}
    return { error: "The download didn't finish. Check your internet connection and try again." };
  }
});

ipcMain.handle("open-release-page", () => {
  const url = (lastCheck && lastCheck.page) || "https://github.com/ADDPOC/embassy-ham-prep/releases/latest";
  if (/^https:\/\/github\.com\/ADDPOC\/embassy-ham-prep\//.test(url)) shell.openExternal(url);
});

app.whenReady().then(() => {
  Menu.setApplicationMenu(null);
  createWindow();
  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") app.quit();
});
