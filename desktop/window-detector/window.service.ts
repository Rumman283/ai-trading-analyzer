import { desktopCapturer, screen } from 'electron';
import { TradingWindow, PlatformType } from './types';
import { ProcessService } from './process.service';
import { MatcherService } from './matcher.service';
import { PlatformService } from './platform.service';

export class WindowService {
  /**
   * Enumerates all desktop windows and detects trading platforms.
   */
  public static async detectTradingWindows(): Promise<TradingWindow[]> {
    const tradingWindows: TradingWindow[] = [];
    
    // desktopCapturer.getSources provides id, name (title), and display info (if bound to one)
    const sources = await desktopCapturer.getSources({ types: ['window'], thumbnailSize: { width: 0, height: 0 } });
    
    for (const source of sources) {
      const windowTitle = source.name;
      
      // Attempt to find corresponding process (Approximate on Windows without native addons)
      const processInfo = await ProcessService.findProcessByTitleApprox(windowTitle);
      
      const processName = processInfo?.name || 'unknown.exe';
      const executablePath = processInfo?.executablePath || '';
      const processId = processInfo?.pid || 0;

      // Match platform
      const match = MatcherService.matchPlatform(windowTitle, processName);

      if (match.type !== PlatformType.UNKNOWN) {
        // Approximate rect and DPI based on primary display if native module isn't available
        const primaryDisplay = screen.getPrimaryDisplay();
        
        let windowRect = {
          x: 0,
          y: 0,
          width: primaryDisplay.workAreaSize.width,
          height: primaryDisplay.workAreaSize.height,
        };

        let tradingWindow: TradingWindow = {
          windowId: source.id,
          windowTitle,
          rect: windowRect,
          dpi: primaryDisplay.scaleFactor * 96,
          monitorId: primaryDisplay.id.toString(),
          processId,
          processName,
          executablePath,
          platformType: match.type,
          confidenceScore: match.confidence,
        };

        // Attach layout regions
        tradingWindow = PlatformService.attachRegions(tradingWindow);
        
        tradingWindows.push(tradingWindow);
      }
    }

    return tradingWindows;
  }
}

export const windowService = new WindowService();
