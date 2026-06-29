export interface MonitorDetails {
  id: string;
  name: string;
  displayId: string;
  width: number;
  height: number;
  scaleFactor: number;
  isPrimary: boolean;
}

export interface CaptureConfig {
  monitorId: string;
  intervalMs: number;
  quality: number; // 0-100 JPEG quality
  targetWidth?: number;
  targetHeight?: number;
}

export interface FrameData {
  buffer: Buffer;
  timestamp: number;
  monitorId: string;
  width: number;
  height: number;
}

export enum CaptureState {
  STOPPED = 'STOPPED',
  RUNNING = 'RUNNING',
  PAUSED = 'PAUSED',
}
