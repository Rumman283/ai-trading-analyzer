import { desktopCapturer, BrowserWindow } from 'electron';
import { CaptureConfig, CaptureState, MonitorDetails } from './types';
import { CAPTURE_CONSTANTS } from './constants';
import { FrameBuffer } from './frame-buffer';
import { CompressionService } from './compression.service';
import { MonitorService } from './monitor.service';

export class CaptureService {
  private state: CaptureState = CaptureState.STOPPED;
  private config: CaptureConfig | null = null;
  private intervalId: NodeJS.Timeout | null = null;
  private frameBuffer: FrameBuffer;
  private currentMonitor: MonitorDetails | null = null;

  constructor() {
    this.frameBuffer = new FrameBuffer();
  }

  public async start(config: CaptureConfig, mainWindow: BrowserWindow): Promise<void> {
    if (this.state !== CaptureState.STOPPED) {
      throw new Error('Capture is already running or paused.');
    }

    const monitors = await MonitorService.getMonitors();
    this.currentMonitor = monitors.find(m => m.id === config.monitorId) || monitors[0];
    
    if (!this.currentMonitor) {
      throw new Error('No monitor found to capture.');
    }

    this.config = {
      ...config,
      intervalMs: Math.max(config.intervalMs, CAPTURE_CONSTANTS.MIN_INTERVAL_MS),
    };

    this.state = CaptureState.RUNNING;
    this.frameBuffer.clear();
    
    this.captureLoop(mainWindow);
  }

  public stop(): void {
    this.state = CaptureState.STOPPED;
    if (this.intervalId) {
      clearTimeout(this.intervalId);
      this.intervalId = null;
    }
    this.frameBuffer.clear();
  }

  public pause(): void {
    if (this.state === CaptureState.RUNNING) {
      this.state = CaptureState.PAUSED;
    }
  }

  public resume(mainWindow: BrowserWindow): void {
    if (this.state === CaptureState.PAUSED) {
      this.state = CaptureState.RUNNING;
      this.captureLoop(mainWindow);
    }
  }

  public getState(): CaptureState {
    return this.state;
  }

  private async captureLoop(mainWindow: BrowserWindow): Promise<void> {
    if (this.state !== CaptureState.RUNNING || !this.config || !this.currentMonitor) {
      return;
    }

    const startTime = Date.now();

    try {
      // desktopCapturer is used directly in main process for thumbnails.
      // For high FPS, a hidden renderer is usually better, but for 250ms interval, 
      // this provides a direct IPC-free (from our side) buffer extraction.
      const sources = await desktopCapturer.getSources({
        types: ['screen'],
        thumbnailSize: { 
          width: this.currentMonitor.width, 
          height: this.currentMonitor.height 
        },
      });

      const source = sources.find(s => s.id === this.currentMonitor?.id);
      
      if (source && source.thumbnail) {
        // Compress nativeImage to JPEG
        const buffer = CompressionService.processImage(
          source.thumbnail,
          this.config.quality,
          this.config.targetWidth,
          this.config.targetHeight
        );

        const frame = {
          buffer,
          timestamp: Date.now(),
          monitorId: this.currentMonitor.id,
          width: this.currentMonitor.width,
          height: this.currentMonitor.height,
        };

        this.frameBuffer.enqueue(frame);

        // Send a notification/event to the renderer that a frame is ready or send the buffer directly
        // For heavy data, we can stream via IPC or save to shared memory. Here we send via IPC.
        if (!mainWindow.isDestroyed()) {
          mainWindow.webContents.send('trading-signal', { type: 'FRAME_READY', timestamp: frame.timestamp });
        }
      }
    } catch (error) {
      console.error('Screen capture error:', error);
      // Auto recovery could be implemented here
    }

    // Calculate time spent to maintain consistent interval
    const elapsedTime = Date.now() - startTime;
    const nextTick = Math.max(0, this.config.intervalMs - elapsedTime);

    if (this.state === CaptureState.RUNNING) {
      this.intervalId = setTimeout(() => this.captureLoop(mainWindow), nextTick);
    }
  }
}

// Singleton instance export
export const captureService = new CaptureService();
