// Gives the page two safe buttons' worth of desktop access: open or save one of our PDFs.
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("hamApp", {
  openPdf: (name) => ipcRenderer.invoke("open-pdf", name),
  savePdf: (name) => ipcRenderer.invoke("save-pdf", name),
});
