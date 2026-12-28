New-Item -ItemType Directory -Force ResourceEdit/PlayerModel/Work/GreetingBuild | Out-Null
Copy-Item ResourceEdit/PlayerModel/Animation/GrocerGreeting.fbx ResourceEdit/PlayerModel/Work/GreetingBuild/
if (!("ModelDrop" -as [type])) { Add-Type @"
using System;
using System.Runtime.InteropServices;
public class ModelDrop {
 [DllImport("kernel32")] static extern IntPtr GlobalAlloc(uint f,int n);
 [DllImport("user32")] static extern IntPtr PostMessage(IntPtr w,int m,IntPtr p,IntPtr l);
 public static void ConvertFile(IntPtr w,string path){
 byte[] b=System.Text.Encoding.Unicode.GetBytes(path+"\0\0");
 var p=GlobalAlloc(64,20+b.Length);
 Marshal.WriteInt32(p,20);Marshal.WriteInt32(p,16,1);
 Marshal.Copy(b,0,p+20,b.Length);
 PostMessage(w,0x233,p,IntPtr.Zero);
 }
}
"@
}
$p=Start-Process -WindowStyle Hidden -WorkingDirectory ResourceEdit/PlayerModel/Work/convert -FilePath (Resolve-Path ResourceEdit/PlayerModel/Work/convert/*exe) -PassThru
try {
 Start-Sleep -Seconds 2
 $p.Refresh(); $p.MainWindowTitle
 if(!$p.MainWindowHandle){throw 'Viewer unavailable'}
 [ModelDrop]::ConvertFile($p.MainWindowHandle,(Resolve-Path ResourceEdit/PlayerModel/Work/GreetingBuild/GrocerGreeting.fbx).Path)
 for($i=0;$i -lt 8 -and !(Test-Path ResourceEdit/PlayerModel/Work/GreetingBuild/GrocerGreeting.mv1);$i++){Start-Sleep -Seconds 1}
 Start-Sleep -Seconds 2
  $p.Refresh();$p.MainWindowTitle; Get-Item ResourceEdit/PlayerModel/Work/GreetingBuild/GrocerGreeting.mv1 | Select-Object Length
}finally{$p.CloseMainWindow()}


Copy-Item -LiteralPath ResourceEdit/PlayerModel/Work/GreetingBuild/GrocerGreeting.mv1 -Destination Project/Data/Model/Player/Animation/GrocerGreeting.mv1 -ErrorAction Stop


Copy-Item ResourceEdit/PlayerModel/Work/GreetingBuild/GrocerGreeting.mv1 ResourceEdit/PlayerModel/Animation/GrocerGreeting.mv1 -Force
