import { PlatformType, PlatformRegions, Rectangle, TradingWindow } from './types';
import { RegionService } from './region.service';

export class PlatformService {
  /**
   * Enhances a matched window with platform-specific structural regions.
   */
  public static attachRegions(window: TradingWindow): TradingWindow {
    if (window.platformType === PlatformType.UNKNOWN) {
      return window; // Don't attach regions if we don't know the platform
    }

    const regions: PlatformRegions = RegionService.calculateRegions(window.rect, window.platformType);
    
    return {
      ...window,
      regions,
    };
  }
}
