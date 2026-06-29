import { PlatformType } from './types';
import { PLATFORM_MATCHERS, BROWSER_EXECUTABLES } from './constants';

export class MatcherService {
  public static matchPlatform(title: string, exeName: string): { type: PlatformType, confidence: number } {
    const lowerTitle = title.toLowerCase();
    const lowerExe = exeName.toLowerCase();

    for (const matcher of PLATFORM_MATCHERS) {
      // Check for standalone app match
      if (matcher.exeKeywords.some(exe => lowerExe.includes(exe))) {
        return { type: matcher.type, confidence: 100 };
      }

      // Check for browser tab match
      if (matcher.titleKeywords.some(keyword => lowerTitle.includes(keyword))) {
        if (BROWSER_EXECUTABLES.some(browser => lowerExe.includes(browser))) {
          return { type: matcher.type, confidence: 85 }; // Browser tabs have slightly lower confidence than native apps
        }
        return { type: matcher.type, confidence: 70 };
      }
    }

    return { type: PlatformType.UNKNOWN, confidence: 0 };
  }

  public static isBrowserTab(exeName: string): boolean {
    const lowerExe = exeName.toLowerCase();
    return BROWSER_EXECUTABLES.some(browser => lowerExe.includes(browser));
  }
}
