import { exec } from 'child_process';
import { promisify } from 'util';

const execAsync = promisify(exec);

export interface ProcessDetails {
  pid: number;
  name: string;
  executablePath: string;
}

export class ProcessService {
  /**
   * Enumerates active processes and their executables.
   * Since this is cross-platform, we use platform-specific commands.
   * For Windows 10/11:
   */
  public static async getWindowsProcesses(): Promise<ProcessDetails[]> {
    if (process.platform !== 'win32') return [];
    
    try {
      // Get processes with their executable paths using WMIC or PowerShell
      // tasklist doesn't easily provide full paths, so we use PowerShell
      const cmd = `powershell -Command "Get-Process | Select-Object Id, ProcessName, Path | ConvertTo-Json"`;
      const { stdout } = await execAsync(cmd);
      
      const processes: any[] = JSON.parse(stdout);
      return processes.map(p => ({
        pid: p.Id,
        name: `${p.ProcessName}.exe`,
        executablePath: p.Path || '',
      }));
    } catch (error) {
      console.warn('Failed to enumerate processes', error);
      return [];
    }
  }

  /**
   * Attempt to find process details by window title matching.
   * (In a pure C++ addon, we would map HWND to PID directly. Here we use an approximation).
   */
  public static async findProcessByTitleApprox(title: string): Promise<ProcessDetails | null> {
    if (process.platform !== 'win32') return null;

    try {
      const cmd = `tasklist /V /FO CSV | findstr /I "${title.substring(0, 15)}"`;
      const { stdout } = await execAsync(cmd);
      
      // Parses output: "chrome.exe","1234","Console","1",...
      const match = stdout.match(/"([^"]+)","([^"]+)"/);
      if (match) {
        const name = match[1];
        const pid = parseInt(match[2], 10);
        return { pid, name, executablePath: '' };
      }
    } catch {
      // Findstr throws if not found
    }
    return null;
  }
}
