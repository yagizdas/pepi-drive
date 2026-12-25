// The only three things the page may ask of the program.
const { contextBridge, ipcRenderer } = require('electron'), hear = f => (e, ...a) => f(...a);
contextBridge.exposeInMainWorld('pepiApp', { full: () => ipcRenderer.invoke('full'), isFull: () => ipcRenderer.invoke('is-full'), quit: () => ipcRenderer.invoke('quit'), onFull: f => { ipcRenderer.on('full', hear(f)); }, onEsc: f => { ipcRenderer.on('esc', hear(f)); } });
