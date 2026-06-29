export enum PlatformType {
  TRADING_VIEW = 'TRADING_VIEW',
  QUOTEX = 'QUOTEX',
  POCKET_OPTION = 'POCKET_OPTION',
  BINOMO = 'BINOMO',
  UNKNOWN = 'UNKNOWN',
}

export interface Rectangle {
  x: number;
  y: number;
  width: number;
  height: number;
}

export interface PlatformRegions {
  header: Rectangle;
  chart: Rectangle;
  rightPanel: Rectangle;
  footer: Rectangle;
  toolbar: Rectangle;
}

export interface TradingWindow {
  windowId: string;
  windowTitle: string;
  rect: Rectangle;
  dpi: number;
  monitorId: string;
  processId: number;
  processName: string;
  executablePath: string;
  platformType: PlatformType;
  confidenceScore: number; // 0 to 100
  regions?: PlatformRegions;
}
