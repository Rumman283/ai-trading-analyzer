import { screen, desktopCapturer } from 'electron';
import { MonitorDetails } from './types';

export class MonitorService {
  /**
   * Gets a list of available displays mapped to desktopCapturer sources.
   */
  public static async getMonitors(): Promise<MonitorDetails[]> {
    const displays = screen.getAllDisplays();
    // Use desktopCapturer to get the source IDs for the screens
    const sources = await desktopCapturer.getSources({ types: ['screen'], thumbnailSize: { width: 0, height: 0 } });

    const monitors: MonitorDetails[] = [];

    for (const display of displays) {
      // Electron internal display ID is often stringified in source.display_id
      const source = sources.find((s) => s.display_id === display.id.toString() || s.id.includes(display.id.toString()));
      
      if (source) {
        monitors.push({
          id: source.id,
          displayId: display.id.toString(),
          name: source.name || `Monitor ${monitors.length + 1}`,
          width: display.bounds.width * display.scaleFactor,
          height: display.bounds.height * display.scaleFactor,
          scaleFactor: display.scaleFactor,
          isPrimary: display.bounds.x === 0 && display.bounds.y === 0, // Roughly primary logic
        });
      }
    }

    // Fallback if mapping fails
    if (monitors.length === 0 && sources.length > 0) {
      for (const source of sources) {
        monitors.push({
          id: source.id,
          displayId: source.display_id,
          name: source.name,
          width: 1920, // Default fallback
          height: 1080,
          scaleFactor: 1,
          isPrimary: monitors.length === 0,
        });
      }
    }

    return monitors;
  }
}
