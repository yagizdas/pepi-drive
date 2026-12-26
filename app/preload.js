// The only things the page may ask of the program: full screen, quit, and what is new about the program itself.
const { contextBridge, ipcRenderer } = require('electron'), hear = f => (e, ...a) => f(...a);
contextBridge.exposeInMainWorld('pepiApp', { full: () => ipcRenderer.invoke('full'), isFull: () => ipcRenderer.invoke('is-full'), quit: () => ipcRenderer.invoke('quit'), onFull: f => { ipcRenderer.on('full', hear(f)); }, onEsc: f => { ipcRenderer.on('esc', hear(f)); },
  game: () => ipcRenderer.invoke('game'), onGame: f => { ipcRenderer.on('game', (e, o) => f(o)); },
  version: () => ipcRenderer.invoke('version'), update: () => ipcRenderer.invoke('update'), renew: () => ipcRenderer.invoke('renew'), onUpdate: f => { ipcRenderer.on('update', (e, o) => f(o)); },
});
