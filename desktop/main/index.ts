import { app, BrowserWindow } from 'electron';
import * as path from 'path';
import * as fs from 'fs';
import * as http from 'http';
import { registerIpcHandlers } from '../ipc/handlers';
import { createTray } from '../tray';

let mainWindow: BrowserWindow | null = null;

// Use both NODE_ENV and app.isPackaged to reliably detect dev environment
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

function createWindow() {
  const preloadPath = path.join(__dirname, '../preload/index.js');

  console.log(`[Diagnostics] NODE_ENV: ${process.env.NODE_ENV}`);
  console.log(`[Diagnostics] app.isPackaged: ${app.isPackaged}`);
  console.log(`[Diagnostics] isDev: ${isDev}`);
  console.log(`[Diagnostics] cwd: ${process.cwd()}`);
  console.log(`[Diagnostics] __dirname: ${__dirname}`);
  console.log(`[Diagnostics] app.getAppPath(): ${app.getAppPath()}`);
  console.log(`[Diagnostics] preload path resolved: ${preloadPath}`);
  console.log(`[Diagnostics] preload exists: ${fs.existsSync(preloadPath)}`);

  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    show: false, // Don't show immediately to prevent flickering
    webPreferences: {
      nodeIntegration: false, // Disable Node Integration for security
      contextIsolation: true, // Enforce Context Isolation
      preload: preloadPath,
      sandbox: true,
    },
  });

  if (isDev) {
    const devUrl = 'http://127.0.0.1:3000'; // Force IPv4 to prevent ERR_CONNECTION_REFUSED on Node 17+ / Windows
    console.log(`[Startup] Waiting for Next.js dev server at: ${devUrl}`);
    
    // In dev, wait for Next.js to be ready via HTTP polling before touching loadURL
    const checkServer = () => {
      const req = http.get(devUrl, (res) => {
        console.log(`[Startup] Next.js dev server is ready (Status: ${res.statusCode}). Loading window...`);
        mainWindow?.loadURL(devUrl).catch((err) => {
          console.error(`[Startup] Final loadURL failed: ${err.message}`);
        });
        mainWindow?.webContents.openDevTools({ mode: 'detach' });
      });
      
      req.on('error', (err) => {
        console.log(`[Startup] Next.js dev server not ready yet. Retrying in 1s... (${err.message})`);
        setTimeout(checkServer, 1000);
      });
    };
    
    checkServer();
  } else {
    const prodPath = path.join(__dirname, '../../renderer/index.html');
    console.log(`[Startup] Attempting to load production file at: ${prodPath}`);
    mainWindow.loadFile(prodPath).catch((err) => {
      console.error(`[Startup] Failed to load production file: ${err.message}`);
    });
  }

  // Gracefully show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
  });

  // Diagnostics
  mainWindow.webContents.on('did-start-loading', () => console.log('[WebContents] did-start-loading'));
  mainWindow.webContents.on('did-finish-load', () => console.log('[WebContents] did-finish-load'));
  
  mainWindow.webContents.on('did-fail-load', (e, code, desc, url, isMainFrame) => {
    console.error(`[WebContents] did-fail-load: ${code} - ${desc} for ${url} (MainFrame: ${isMainFrame})`);
  });
  
  mainWindow.webContents.on('render-process-gone', (e, details) => {
    console.error(`[WebContents] render-process-gone: ${details.reason} (exitCode: ${details.exitCode})`);
  });

  mainWindow.on('unresponsive', () => console.error('[BrowserWindow] unresponsive'));
  
  mainWindow.webContents.on('console-message', (event, level, message, line, sourceId) => {
    console.log(`[Renderer Console] [Level: ${level}] ${message} (${sourceId}:${line})`);
  });
  
  mainWindow.webContents.on('page-title-updated', (e, title) => {
    console.log(`[WebContents] page-title-updated: ${title}`);
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

// Auto Start Configuration
app.setLoginItemSettings({
  openAtLogin: true,
  path: app.getPath('exe'),
});

import { spawn, ChildProcess } from 'child_process';

let orchestratorProcess: ChildProcess | null = null;

function startOrchestrator() {
  const pythonPath = 'python'; // or specific virtualenv path
  const scriptPath = path.join(app.getAppPath(), '../backend/orchestrator/orchestrator.py');
  
  orchestratorProcess = spawn(pythonPath, [scriptPath]);
  console.log('✔ Process started: Python Orchestrator');
  
  orchestratorProcess.stdout?.on('data', (data) => {
    const lines = data.toString().split('\n');
    lines.forEach((line: string) => {
      if (!line.trim()) return;
      try {
        const payload = JSON.parse(line);
        if (payload.type === 'ENGINE_ERROR') {
          console.error(`✔ ENGINE_ERROR full payload: ${line}`);
        } else {
          console.log(`✔ JSON received: ${payload.type || 'Unknown payload type'}`);
        }
        if (mainWindow && !mainWindow.isDestroyed()) {
          mainWindow.webContents.send('orchestrator-event', payload);
          console.log('✔ IPC event sent: orchestrator-event');
        }
      } catch(e) {
        // Not JSON, ignore or log
      }
    });
  });
  
  orchestratorProcess.stderr?.on('data', (data) => {
    console.error(`Orchestrator Error: ${data}`);
  });
  
  // Dummy ping loop to simulate frame capture events feeding the orchestrator
  // In reality, this would be tied to the desktopCapturer loop.
  setInterval(() => {
    if (orchestratorProcess && orchestratorProcess.stdin) {
        // Send a complete mock OHLC payload to trigger the pipeline without crashing
        const mockOhlc = [
          { index: 0, open: 100, high: 105, low: 95, close: 104 },
          { index: 1, open: 104, high: 108, low: 102, close: 106 },
          { index: 2, open: 106, high: 115, low: 105, close: 114 },
          { index: 3, open: 114, high: 118, low: 110, close: 112 }
        ];
        orchestratorProcess.stdin.write(JSON.stringify({ cmd: "ANALYZE", ohlc: mockOhlc }) + "\n");
    }
  }, 1000); // 1 FPS for demo
}

app.whenReady().then(() => {
  registerIpcHandlers();
  createWindow();
  startOrchestrator();
  
  if (mainWindow) {
    createTray(mainWindow);
  }

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

// Run as Background Service: prevent quitting when windows are closed
app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    // We don't quit here, ensuring background execution continues via Tray
  }
});

app.on('will-quit', () => {
  if (orchestratorProcess) {
    orchestratorProcess.kill();
  }
});
