// Gives the page a small, safe set of desktop actions: open or save our PDFs, and check for and install updates.
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("hamApp", {
  openPdf: (name) => ipcRenderer.invoke("open-pdf", name),
  savePdf: (name) => ipcRenderer.invoke("save-pdf", name),
  version: () => ipcRenderer.invoke("app-version"),
  checkUpdate: () => ipcRenderer.invoke("check-update"),
  installUpdate: () => ipcRenderer.invoke("install-update"),
  openReleasePage: () => ipcRenderer.invoke("open-release-page"),
  onUpdateProgress: (cb) => {
    const fn = (_e, pct) => cb(pct);
    ipcRenderer.on("update-progress", fn);
    return () => ipcRenderer.removeListener("update-progress", fn);
  },
});
