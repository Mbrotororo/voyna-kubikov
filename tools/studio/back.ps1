# Развернуть Studio позади остальных окон, не забирая фокус
Add-Type @'
using System; using System.Runtime.InteropServices;
public class WB { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, uint f); [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint p); [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h); }
'@
$p = Get-Process RobloxStudioBeta | Where-Object { $_.MainWindowTitle -match "voyna-kubikov" } | Select-Object -First 1
$h = $p.MainWindowHandle
if ([WB]::IsIconic($h)) { [void][WB]::ShowWindow($h, 4) }
[void][WB]::SetWindowPos($h, [IntPtr]1, 0, 0, 0, 0, 0x13)
$q = [uint32]0; [void][WB]::GetWindowThreadProcessId([WB]::GetForegroundWindow(), [ref]$q)
"front: " + (Get-Process -Id $q).ProcessName + " studio iconic: " + [WB]::IsIconic($h)
