import { ipcMain, app, BrowserWindow } from 'electron';
import { captureService } from '../capture/capture.service';
import { MonitorService } from '../capture/monitor.service';

export function registerIpcHandlers() {
  ipcMain.handle('get-app-version', () => {
    return app.getVersion();
  });

  ipcMain.handle('minimize-app', (event) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (window) window.minimize();
  });

  ipcMain.handle('close-app', (event) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (window) {
      window.hide();
    }
  });

  // Screen Capture Handlers
  ipcMain.handle('get-monitors', async () => {
    return await MonitorService.getMonitors();
  });

  ipcMain.handle('start-capture', async (event, config) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (window) {
      await captureService.start(config, window);
    }
  });

  ipcMain.handle('stop-capture', () => {
    captureService.stop();
  });

  ipcMain.handle('pause-capture', () => {
    captureService.pause();
  });

  ipcMain.handle('resume-capture', (event) => {
    const window = BrowserWindow.fromWebContents(event.sender);
    if (window) {
      captureService.resume(window);
    }
  });

  ipcMain.handle('get-capture-state', () => {
    return captureService.getState();
  });

  // Window Detection Handlers
  ipcMain.handle('detect-trading-windows', async () => {
    const { WindowService } = require('../window-detector/window.service');
    return await WindowService.detectTradingWindows();
  });
}
