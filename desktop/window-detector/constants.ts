import { PlatformType } from './types';

export const PLATFORM_MATCHERS = [
  {
    type: PlatformType.TRADING_VIEW,
    titleKeywords: ['tradingview', 'chart', 'financial'],
    exeKeywords: ['tradingview.exe'],
  },
  {
    type: PlatformType.QUOTEX,
    titleKeywords: ['quotex', 'qxbroker'],
    exeKeywords: [], // Usually running in a browser
  },
  {
    type: PlatformType.POCKET_OPTION,
    titleKeywords: ['pocket option', 'pocketoption'],
    exeKeywords: [],
  },
  {
    type: PlatformType.BINOMO,
    titleKeywords: ['binomo'],
    exeKeywords: [],
  },
];

export const BROWSER_EXECUTABLES = [
  'chrome.exe',
  'msedge.exe',
  'brave.exe',
  'firefox.exe',
  'opera.exe'
];
