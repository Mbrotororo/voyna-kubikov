# развернуть Studio позади остальных окон, не отбирая экран у хозяина (свёрнутая Studio мир не рисует)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class B { [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h); [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, uint f); }
"@
$h = (Get-Process RobloxStudioBeta | Where-Object { $_.MainWindowTitle -match "voyna-kubikov" } | Select-Object -First 1).MainWindowHandle
if ([B]::IsIconic($h)) { [void][B]::ShowWindow($h, 4) }
[void][B]::SetWindowPos($h, [IntPtr]1, 0, 0, 0, 0, 0x13)
"iconic " + [B]::IsIconic($h)
