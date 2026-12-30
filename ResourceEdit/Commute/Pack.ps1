# 収録したJPEGをゲーム用の無音Motion JPEGにまとめる。
$ErrorActionPreference='Stop'
$frames=Join-Path $PSScriptRoot '../LessonFrames'
$out=Join-Path $PSScriptRoot '../../Project/Data/Lessons'
New-Item -ItemType Directory -Force $out | Out-Null
$events=Get-Content (Join-Path $frames 'events.txt')
$transfers=@($events | Where-Object {$_ -match ' transfer '} | Select-Object -Last 4)
if(($transfers -join ',') -ne '264 transfer 1,714 transfer 1,960 transfer 1,1074 transfer 1'){throw 'Incomplete recording'}
$i=0
foreach($name in 'Take','Give','Boost'){
    $stream=[IO.MemoryStream]::new()
    try{
        $count=if($name -in 'Take','Give'){450}else{300}
        for($j=0;$j -lt $count;$j++){
            $file=Join-Path $frames ('{0:D4}.jpg' -f $i)
            $bytes=[IO.File]::ReadAllBytes($file)
            if($bytes[0] -ne 255 -or $bytes[1] -ne 216 -or $bytes[-2] -ne 255 -or $bytes[-1] -ne 217){throw $file}
            $stream.Write($bytes,0,$bytes.Length)
            $i++
        }
        [IO.File]::WriteAllBytes((Join-Path $out "$name.mjpg"),$stream.ToArray())
    }finally{$stream.Dispose()}
}
