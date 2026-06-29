import { app, BrowserWindow } from 'electron';
import * as path from 'path';
import { registerIpcHandlers } from '../ipc/handlers';
import { createTray } from '../tray';

let mainWindow: BrowserWindow | null = null;

const isDev = !app.isPackaged;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    show: false, // Don't show immediately to prevent flickering
    webPreferences: {
      nodeIntegration: false, // Disable Node Integration for security
      contextIsolation: true, // Enforce Context Isolation
      preload: path.join(__dirname, '../preload/index.js'),
      sandbox: true,
    },
  });

  if (isDev) {
    // In dev, load Next.js localhost
    mainWindow.loadURL('http://localhost:3000');
    mainWindow.webContents.openDevTools({ mode: 'detach' });
  } else {
    // In prod, load the static HTML file
    mainWindow.loadFile(path.join(__dirname, '../../renderer/index.html'));
  }

  // Gracefully show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
  });

  // Diagnostics
  mainWindow.webContents.on('did-start-loading', () => console.log('[WebContents] did-start-loading'));
  mainWindow.webContents.on('did-finish-load', () => {
    console.log('[WebContents] did-finish-load');
  });
  mainWindow.webContents.on('did-fail-load', (e, code, desc) => console.error(`[WebContents] did-fail-load: ${code} - ${desc}`));
  mainWindow.webContents.on('render-process-gone', (e, details) => console.error(`[WebContents] render-process-gone: ${details.reason}`));
  mainWindow.webContents.on('console-message', (event, level, message, line, sourceId) => {
    console.log(`[Renderer Console] [Level: ${level}] ${message} (${sourceId}:${line})`);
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
        console.log(`✔ JSON received: ${payload.type || 'Unknown payload type'}`);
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
