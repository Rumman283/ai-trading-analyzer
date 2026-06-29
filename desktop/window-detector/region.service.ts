import { PlatformType, Rectangle, PlatformRegions } from './types';

export class RegionService {
  /**
   * Automatically identifies structural areas of a trading platform 
   * in a resolution-independent way using standard layout ratios.
   * 
   * Note: This does not use hardcoded absolute coordinates.
   */
  public static calculateRegions(rect: Rectangle, platform: PlatformType): PlatformRegions {
    const { x, y, width, height } = rect;

    // Standard Layout Ratios (Approximations for resolution independence)
    // Header is usually top 6%
    // Right panel (Order entry) is usually right 20%
    // Footer (Timeframe/indicators) is usually bottom 5%
    // Toolbar (Drawing tools) is usually left 4%

    const headerHeight = Math.floor(height * 0.06);
    const rightPanelWidth = Math.floor(width * 0.20);
    const footerHeight = Math.floor(height * 0.05);
    const leftToolbarWidth = Math.floor(width * 0.04);

    return {
      header: {
        x,
        y,
        width,
        height: headerHeight,
      },
      toolbar: {
        x,
        y: leftToolbarWidth,
        width: leftToolbarWidth,
        height: height - headerHeight - footerHeight,
      },
      rightPanel: {
        x: x + width - rightPanelWidth,
        y: y + headerHeight,
        width: rightPanelWidth,
        height: height - headerHeight - footerHeight,
      },
      footer: {
        x,
        y: y + height - footerHeight,
        width,
        height: footerHeight,
      },
      chart: {
        x: x + leftToolbarWidth,
        y: y + headerHeight,
        width: width - leftToolbarWidth - rightPanelWidth,
        height: height - headerHeight - footerHeight,
      },
    };
  }
}
