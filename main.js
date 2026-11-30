// Embassy Ham License Prep: desktop app shell.
// Shows app/index.html in a window. Works fully offline.
const { app, BrowserWindow, ipcMain, shell, dialog, Menu } = require("electron");
const path = require("path");
const fs = require("fs");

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
