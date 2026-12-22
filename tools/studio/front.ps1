# вывести Studio вперёд (перед шагами с мышкой)
Add-Type @"
using System; using System.Runtime.InteropServices;
public class F { [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c); [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h); [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr h, bool a);
[DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); }
"@
$h = (Get-Process RobloxStudioBeta | Where-Object { $_.MainWindowTitle -match "voyna-kubikov" } | Select-Object -First 1).MainWindowHandle
[F]::SwitchToThisWindow($h, $true); Start-Sleep -Milliseconds 400; [void][F]::SetForegroundWindow($h); Start-Sleep -Milliseconds 300
"front " + ([F]::GetForegroundWindow() -eq $h)
