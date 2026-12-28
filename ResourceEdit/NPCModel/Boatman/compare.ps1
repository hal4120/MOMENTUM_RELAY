Set-Location $PSScriptRoot
Add-Type -AssemblyName System.Drawing
$bmp=[Drawing.Bitmap]::new(1440,1410)
$g=[Drawing.Graphics]::FromImage($bmp)
$g.Clear([Drawing.Color]::FromArgb(31,35,43))
$i=0
foreach($name in 'Draft','HD','Face','View','FullHD','Idle'){
$im=[Drawing.Image]::FromFile((Resolve-Path "$name.png").Path)
$g.DrawImageUnscaled($im,480*($i%3),$(if($i -lt 3){60}else{540}))
$im.Dispose()
$i++
}
$i=0
foreach($name in '01   DRAFT   /   IDLE VIEW','02   HD','03   OPTIMIZED'){
$g.DrawString($name,[Drawing.Font]::new('Segoe UI',14),[Drawing.Brushes]::White,20+480*$i,15)
$i++
}
$bmp.Save("$PWD/Comparison.png",[Drawing.Imaging.ImageFormat]::Png)
$g.Dispose()
$bmp.Dispose()
