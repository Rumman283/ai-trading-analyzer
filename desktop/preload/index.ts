import { contextBridge, ipcRenderer } from 'electron';

// Expose safe APIs to the renderer process
contextBridge.exposeInMainWorld('electronAPI', {
  getVersion: () => ipcRenderer.invoke('get-app-version'),
  minimizeApp: () => ipcRenderer.invoke('minimize-app'),
  closeApp: () => ipcRenderer.invoke('close-app'),
  
  // Future listener for receiving signals from background service
  onSignal: (callback: (signal: any) => void) => {
    ipcRenderer.on('trading-signal', (_event, value) => callback(value));
  },

  // Orchestrator Bridge
  onOrchestratorEvent: (callback: (payload: any) => void) => {
    ipcRenderer.on('orchestrator-event', (_event, payload) => callback(payload));
  },

  // Screen Capture APIs
  getMonitors: () => ipcRenderer.invoke('get-monitors'),
  startCapture: (config: any) => ipcRenderer.invoke('start-capture', config),
  stopCapture: () => ipcRenderer.invoke('stop-capture'),
  pauseCapture: () => ipcRenderer.invoke('pause-capture'),
  resumeCapture: () => ipcRenderer.invoke('resume-capture'),
  getCaptureState: () => ipcRenderer.invoke('get-capture-state'),

  // Window Detection APIs
  detectTradingWindows: () => ipcRenderer.invoke('detect-trading-windows'),
});
