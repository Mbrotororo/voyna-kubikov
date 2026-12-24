# win.ps1 ширина высота [x y] — размер окна Studio для съёмки (может быть больше экрана). Вернуть как было: win.ps1 2560 1392 0 20
param([int]$w,[int]$h,[int]$x=0,[int]$y=0)
Add-Type @"
using System;using System.Runtime.InteropServices;
public class FW{[DllImport("user32.dll",SetLastError=true)]public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int cx,int cy,uint f);[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);[DllImport("user32.dll")]public static extern bool IsZoomed(IntPtr h);[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();public struct R{public int a,b,c,d;}}
"@
[FW]::SetProcessDPIAware() | Out-Null
$p=Get-Process RobloxStudioBeta | ? { $_.MainWindowTitle -match "voyna-kubikov" } | select -First 1
$hw=$p.MainWindowHandle
if([FW]::IsZoomed($hw)){[FW]::ShowWindow($hw,4)|Out-Null; Start-Sleep -Milliseconds 400}
# 0x4 без смены порядка, 0x10 без фокуса, 0x400 без ограничения размером экрана
[FW]::SetWindowPos($hw,[IntPtr]::Zero,$x,$y,$w,$h,0x414)|Out-Null
Start-Sleep -Milliseconds 700
$r=New-Object FW+R;[FW]::GetWindowRect($hw,[ref]$r)|Out-Null
"hwnd $hw rect $($r.a),$($r.b) $($r.c-$r.a)x$($r.d-$r.b)"
