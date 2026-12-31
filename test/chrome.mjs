// Where Chrome is and which graphics switches it needs, on a Mac and on Windows. Used by the test scripts.
import { existsSync, rmSync } from 'fs'; import { fileURLToPath } from 'url';
const win = process.platform === 'win32', places = win ? ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'] : ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome'];
// Takes a run's own temporary folders away when it ends: each holds the whole page and a browser profile, and hundreds of them once filled a drive
export const tidy = (...dirs) => process.on('exit', () => { for (const d of dirs) try { rmSync(d, { recursive: true, force: true, maxRetries: 8, retryDelay: 150 }); } catch { } });
export const CHROME = process.env.CHROME || places.find(p => existsSync(p)) || places[0], ANGLE = win ? '--use-angle=d3d11' : '--use-angle=metal', here = (path, base) => fileURLToPath(new URL(path, base));
