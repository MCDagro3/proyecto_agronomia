param(
    [int]$Fps = 20,
    [int]$Seconds = 6,
    [string[]]$Only = @()
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$ReelDir = $PSScriptRoot
$RepoRoot = (Resolve-Path -LiteralPath (Join-Path $ReelDir '..\..')).Path
$OutputDir = Join-Path $ReelDir 'assets\pixel_art'
New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null

$ffmpeg = Get-ChildItem -LiteralPath (
    Join-Path $RepoRoot '.venv\Lib\site-packages\imageio_ffmpeg\binaries'
) -Filter 'ffmpeg-*.exe' -File -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $ffmpeg) {
    $command = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if (-not $command) {
        throw 'No se encontró FFmpeg. Instala imageio-ffmpeg en el entorno del proyecto.'
    }
    $FfmpegPath = $command.Source
} else {
    $FfmpegPath = $ffmpeg.FullName
}

$BaseWidth = 180
$BaseHeight = 320
$Scale = 6
$Width = $BaseWidth * $Scale
$Height = $BaseHeight * $Scale
$Frames = $Fps * $Seconds

function New-Color([int]$R, [int]$G, [int]$B, [int]$A = 255) {
    return [System.Drawing.Color]::FromArgb($A, $R, $G, $B)
}

function Mix-Color($A, $B, [double]$T) {
    $T = [Math]::Max(0, [Math]::Min(1, $T))
    return New-Color `
        ([int]($A.R + ($B.R - $A.R) * $T)) `
        ([int]($A.G + ($B.G - $A.G) * $T)) `
        ([int]($A.B + ($B.B - $A.B) * $T))
}

function Fill-Rect($Graphics, $Color, [int]$X, [int]$Y, [int]$W, [int]$H) {
    $brush = [System.Drawing.SolidBrush]::new($Color)
    try { $Graphics.FillRectangle($brush, $X, $Y, $W, $H) }
    finally { $brush.Dispose() }
}

function Fill-Ellipse($Graphics, $Color, [int]$X, [int]$Y, [int]$W, [int]$H) {
    $brush = [System.Drawing.SolidBrush]::new($Color)
    try { $Graphics.FillEllipse($brush, $X, $Y, $W, $H) }
    finally { $brush.Dispose() }
}

function Fill-Polygon($Graphics, $Color, [object[]]$Coordinates) {
    $points = [System.Drawing.Point[]]@(
        foreach ($pair in $Coordinates) {
            [System.Drawing.Point]::new([int]$pair[0], [int]$pair[1])
        }
    )
    $brush = [System.Drawing.SolidBrush]::new($Color)
    try { $Graphics.FillPolygon($brush, $points) }
    finally { $brush.Dispose() }
}

function Draw-Mountains($Graphics, $BackColor, $FrontColor) {
    Fill-Polygon $Graphics $BackColor @(
        @(0, 158), @(24, 123), @(43, 143), @(67, 105), @(96, 148),
        @(127, 112), @(180, 152), @(180, 204), @(0, 204)
    )
    Fill-Polygon $Graphics $FrontColor @(
        @(0, 178), @(27, 147), @(50, 169), @(82, 132), @(111, 173),
        @(148, 139), @(180, 170), @(180, 210), @(0, 210)
    )
}

function Draw-CornPlant(
    $Graphics,
    [int]$X,
    [int]$BaseY,
    [int]$PlantHeight,
    $StemColor,
    $LeafColor,
    [int]$Droop = 0
) {
    if ($PlantHeight -lt 4) { return }
    $top = $BaseY - $PlantHeight
    Fill-Rect $Graphics $StemColor ($X - 1) $top 3 $PlantHeight
    $leafCount = [Math]::Max(1, [int]($PlantHeight / 11))
    for ($index = 1; $index -le $leafCount; $index++) {
        $leafY = $BaseY - [int]($PlantHeight * $index / ($leafCount + 1))
        $length = [Math]::Max(5, [int](5 + $PlantHeight / 8 - $index))
        $bend = [int]($Droop * $index / [Math]::Max($leafCount, 1))
        if ($index % 2 -eq 0) {
            Fill-Polygon $Graphics $LeafColor @(
                @($X, $leafY), @(($X + $length), ($leafY - 4 + $bend)),
                @(($X + $length - 2), ($leafY + 1 + $bend)), @(($X + 1), ($leafY + 3))
            )
        } else {
            Fill-Polygon $Graphics $LeafColor @(
                @($X, $leafY), @(($X - $length), ($leafY - 4 + $bend)),
                @(($X - $length + 2), ($leafY + 1 + $bend)), @(($X - 1), ($leafY + 3))
            )
        }
    }
    if ($PlantHeight -gt 42) {
        $Tassel = New-Color 233 185 68
        Fill-Rect $Graphics $Tassel ($X - 1) ($top - 7) 2 7
        Fill-Rect $Graphics $Tassel ($X - 5) ($top - 5) 5 2
        Fill-Rect $Graphics $Tassel ($X + 1) ($top - 5) 5 2
    }
}

function Draw-FieldRows($Graphics, $Ground, $RowColor) {
    Fill-Rect $Graphics $Ground 0 210 $BaseWidth 110
    for ($x = -15; $x -lt $BaseWidth + 20; $x += 24) {
        Fill-Polygon $Graphics $RowColor @(
            @($x, 320), @(($x + 7), 320), @(($x + 66), 210), @(($x + 61), 210)
        )
    }
}

function Save-UpscaledFrame($Bitmap, [string]$Path) {
    $large = [System.Drawing.Bitmap]::new(
        $Width, $Height, [System.Drawing.Imaging.PixelFormat]::Format24bppRgb
    )
    $graphics = [System.Drawing.Graphics]::FromImage($large)
    try {
        $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
        $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::Half
        $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
        $graphics.DrawImage($Bitmap, 0, 0, $Width, $Height)
        $large.Save($Path, [System.Drawing.Imaging.ImageFormat]::Png)
    } finally {
        $graphics.Dispose()
        $large.Dispose()
    }
}

$rainSeed = [System.Random]::new(2026)
$rainDrops = @(
    for ($i = 0; $i -lt 95; $i++) {
        [pscustomobject]@{
            X = $rainSeed.Next(0, $BaseWidth)
            Y = $rainSeed.Next(0, 235)
            Speed = $rainSeed.Next(5, 10)
            Length = $rainSeed.Next(3, 7)
        }
    }
)

function Draw-RainFrame($Graphics, [int]$Frame, [int]$Total) {
    $Sky1 = New-Color 33 65 72
    $Sky2 = New-Color 58 91 96
    Fill-Rect $Graphics $Sky1 0 0 $BaseWidth 110
    Fill-Rect $Graphics $Sky2 0 110 $BaseWidth 100
    Draw-Mountains $Graphics (New-Color 44 69 67) (New-Color 39 76 64)
    Draw-FieldRows $Graphics (New-Color 38 79 53) (New-Color 27 60 42)

    # Nubes por bloques; el desplazamiento cierra exactamente al final del loop.
    $cloudOffset = [int](4 * [Math]::Sin(2 * [Math]::PI * $Frame / $Total))
    foreach ($cloudX in @(-18, 38, 104, 162)) {
        $x = $cloudX + $cloudOffset
        Fill-Rect $Graphics (New-Color 30 49 55) $x 35 50 12
        Fill-Rect $Graphics (New-Color 38 57 62) ($x + 9) 27 29 12
        Fill-Rect $Graphics (New-Color 48 67 72) ($x + 20) 22 18 9
    }

    foreach ($plantX in 12, 34, 58, 84, 111, 139, 165) {
        $sway = [int](2 * [Math]::Sin(2 * [Math]::PI * ($Frame / $Total + $plantX / 90)))
        Draw-CornPlant $Graphics ($plantX + $sway) 286 58 `
            (New-Color 75 139 68) (New-Color 55 117 59)
    }

    $motionFrame = $Frame * (10.0 / $Fps)
    foreach ($drop in $rainDrops) {
        $y = ($drop.Y + [int]($motionFrame * $drop.Speed)) % 245
        $x = ($drop.X - [int]($motionFrame * 1.6)) % $BaseWidth
        if ($x -lt 0) { $x += $BaseWidth }
        Fill-Rect $Graphics (New-Color 126 185 207) $x $y 1 $drop.Length
        if (($Frame + $drop.X) % 19 -eq 0 -and $y -gt 205) {
            Fill-Rect $Graphics (New-Color 99 161 185) ($x - 2) 303 5 1
        }
    }
}

function Draw-GrowthFrame($Graphics, [int]$Frame, [int]$Total) {
    $progress = $Frame / [double]($Total - 1)
    Fill-Rect $Graphics (New-Color 91 157 183) 0 0 $BaseWidth 150
    Fill-Rect $Graphics (New-Color 164 201 203) 0 150 $BaseWidth 60
    $sunX = [int](18 + 130 * $progress)
    $sunY = [int](92 - 45 * [Math]::Sin([Math]::PI * $progress))
    Fill-Ellipse $Graphics (New-Color 239 187 76) ($sunX - 9) ($sunY - 9) 18 18
    Draw-Mountains $Graphics (New-Color 80 112 101) (New-Color 57 104 76)
    Draw-FieldRows $Graphics (New-Color 88 65 42) (New-Color 70 49 32)

    # Pequeñas semillas visibles al inicio.
    foreach ($x in 27, 58, 90, 122, 153) {
        if ($progress -lt 0.20) {
            Fill-Rect $Graphics (New-Color 223 167 60) ($x - 2) 274 4 3
        }
        $start = 0.08 + [Math]::Abs(90 - $x) / 900.0
        $local = [Math]::Max(0, [Math]::Min(1, ($progress - $start) / 0.63))
        $height = [int](6 + 76 * ($local * $local * (3 - 2 * $local)))
        Draw-CornPlant $Graphics $x 278 $height `
            (New-Color 82 153 65) (New-Color 54 130 58)
    }
    if ($progress -lt 0.12) {
        Fill-Rect $Graphics (New-Color 120 83 46) 0 270 $BaseWidth 12
    }
}

function Draw-DroughtFrame($Graphics, [int]$Frame, [int]$Total) {
    $progress = $Frame / [double]($Total - 1)
    $wetSky = New-Color 104 164 183
    $drySky = New-Color 214 157 91
    $wetGround = New-Color 80 91 45
    $dryGround = New-Color 135 83 45
    $green = New-Color 61 128 57
    $yellow = New-Color 176 135 54
    $sky = Mix-Color $wetSky $drySky $progress
    $ground = Mix-Color $wetGround $dryGround $progress
    $leaf = Mix-Color $green $yellow $progress

    Fill-Rect $Graphics $sky 0 0 $BaseWidth 210
    $sunSize = [int](16 + 10 * $progress)
    Fill-Ellipse $Graphics (New-Color 244 184 66) (135 - $sunSize / 2) 39 $sunSize $sunSize
    Draw-Mountains $Graphics (Mix-Color (New-Color 79 113 102) (New-Color 152 105 70) $progress) `
        (Mix-Color (New-Color 56 101 73) (New-Color 126 80 50) $progress)
    Draw-FieldRows $Graphics $ground (Mix-Color (New-Color 59 70 38) (New-Color 101 59 38) $progress)

    foreach ($x in 13, 38, 65, 93, 121, 149, 171) {
        $height = [int](58 - 14 * $progress)
        $droop = [int](13 * $progress)
        Draw-CornPlant $Graphics $x 286 $height $leaf $leaf $droop
    }

    $cracks = [int](16 * $progress)
    for ($i = 0; $i -lt $cracks; $i++) {
        $x = (17 + $i * 29) % 176
        $y = 286 + (($i * 11) % 27)
        Fill-Rect $Graphics (New-Color 72 43 32) $x $y 8 2
        Fill-Rect $Graphics (New-Color 72 43 32) ($x + 5) ($y - 5) 2 7
    }
    if ($progress -gt 0.48) {
        $heatOffset = [int](2 * [Math]::Sin(2 * [Math]::PI * $Frame / 8))
        Fill-Rect $Graphics (New-Color 235 196 123 150) (22 + $heatOffset) 77 18 2
        Fill-Rect $Graphics (New-Color 235 196 123 150) (72 - $heatOffset) 96 22 2
        Fill-Rect $Graphics (New-Color 235 196 123 150) (116 + $heatOffset) 70 20 2
    }
}

function Draw-HookFrame($Graphics, [int]$Frame, [int]$Total) {
    $progress = $Frame / [double]($Total - 1)
    Fill-Rect $Graphics (Mix-Color (New-Color 20 55 65) (New-Color 104 169 190) $progress) 0 0 $BaseWidth 210
    $sunY = [int](150 - 96 * $progress)
    Fill-Ellipse $Graphics (New-Color 242 185 69) 135 $sunY 20 20
    Draw-Mountains $Graphics (New-Color 61 91 81) (New-Color 43 99 68)
    Draw-FieldRows $Graphics (New-Color 92 67 42) (New-Color 68 49 34)

    foreach ($x in 18, 43, 69, 96, 123, 150, 173) {
        $delay = [Math]::Abs(96 - $x) / 620.0
        $local = [Math]::Max(0, [Math]::Min(1, ($progress - $delay) / 0.72))
        $height = [int](5 + 65 * ($local * $local * (3 - 2 * $local)))
        Draw-CornPlant $Graphics $x 288 $height (New-Color 84 154 65) (New-Color 51 124 57)
    }
    for ($i = 0; $i -lt 8; $i++) {
        $sparkle = ($Frame + $i * 7) % 28
        if ($sparkle -lt 4) {
            $sx = 12 + (($i * 31) % 158)
            $sy = 176 + (($i * 17) % 54)
            Fill-Rect $Graphics (New-Color 239 196 79) $sx $sy 3 1
            Fill-Rect $Graphics (New-Color 239 196 79) ($sx + 1) ($sy - 1) 1 3
        }
    }
}

$script:MexicoPolygons = $null

function Initialize-MexicoPolygons {
    if ($null -ne $script:MexicoPolygons) { return }
    $script:MexicoPolygons = @()
    $geoJsonPath = Join-Path $RepoRoot 'data\interim\inegi\estados_mexico_inegi.geojson'
    if (-not (Test-Path -LiteralPath $geoJsonPath)) { return }

    $geo = Get-Content -Raw -Encoding UTF8 -LiteralPath $geoJsonPath | ConvertFrom-Json
    $polygons = [System.Collections.Generic.List[object]]::new()
    foreach ($feature in $geo.features) {
        foreach ($polygon in $feature.geometry.coordinates) {
            if ($polygon.Count -eq 0) { continue }
            $ring = $polygon[0]
            if ($ring.Count -lt 3) { continue }
            $step = [Math]::Max(1, [int][Math]::Ceiling($ring.Count / 700.0))
            $points = [System.Collections.Generic.List[object]]::new()
            for ($i = 0; $i -lt $ring.Count; $i += $step) {
                $lon = [double]$ring[$i][0]
                $lat = [double]$ring[$i][1]
                if ($lon -lt -119 -or $lon -gt -85 -or $lat -lt 13 -or $lat -gt 34) { continue }
                $x = [int][Math]::Round(15 + (($lon + 118) / 32.0) * 155)
                $y = [int][Math]::Round(67 + ((33 - $lat) / 19.0) * 98)
                $points.Add([int[]]@($x, $y))
            }
            if ($points.Count -ge 3) {
                $polygons.Add([object]$points.ToArray())
            }
        }
    }
    $script:MexicoPolygons = $polygons.ToArray()
}

function Draw-MexicoFrame($Graphics, [int]$Frame, [int]$Total) {
    Fill-Rect $Graphics (New-Color 13 46 55) 0 0 $BaseWidth $BaseHeight
    Fill-Rect $Graphics (New-Color 24 75 82) 0 190 $BaseWidth 130
    $map = New-Color 89 150 77
    Initialize-MexicoPolygons
    if ($script:MexicoPolygons.Count -gt 0) {
        foreach ($polygon in $script:MexicoPolygons) {
            Fill-Polygon $Graphics $map $polygon
        }
    } else {
        # Respaldo simplificado cuando aún no se han descargado las geometrías.
        Fill-Polygon $Graphics $map @(
            @(22, 75), @(31, 79), @(34, 91), @(37, 103), @(42, 116), @(41, 132),
            @(37, 145), @(31, 137), @(28, 122), @(25, 106), @(22, 91)
        )
        Fill-Polygon $Graphics $map @(
            @(43, 79), @(57, 70), @(75, 72), @(91, 70), @(106, 77), @(116, 91),
            @(123, 103), @(121, 118), @(128, 131), @(139, 141), @(149, 139),
            @(153, 127), @(166, 125), @(172, 134), @(166, 142), @(154, 141),
            @(146, 153), @(135, 149), @(123, 144), @(110, 144), @(99, 137),
            @(90, 128), @(86, 116), @(78, 111), @(72, 101), @(63, 94), @(52, 88)
        )
    }

    $spots = @(@(31, 103), @(56, 82), @(76, 87), @(96, 88), @(114, 103), @(138, 141), @(159, 134))
    for ($i = 0; $i -lt $spots.Count; $i++) {
        $pulse = (($Frame + $i * 4) % 20) -lt 8
        $size = if ($pulse) { 5 } else { 3 }
        $px = [int]$spots[$i][0]
        $py = [int]$spots[$i][1]
        Fill-Rect $Graphics (New-Color 239 188 74) ($px - [int]($size / 2)) ($py - [int]($size / 2)) $size $size
    }

    # Onda discreta que sugiere observaciones a través del tiempo sin competir
    # con el subtítulo de la escena.
    for ($i = 0; $i -lt 12; $i++) {
        $height = 2 + (($Frame + $i * 3) % 9)
        Fill-Rect $Graphics (New-Color 72 132 113) (20 + $i * 12) (307 - $height) 6 $height
    }
}

function Draw-SourcesFrame($Graphics, [int]$Frame, [int]$Total) {
    Fill-Rect $Graphics (New-Color 18 54 59) 0 0 $BaseWidth $BaseHeight
    $pulse = [int](2 * [Math]::Sin(2 * [Math]::PI * $Frame / $Total))

    # Clima: nube, lluvia y sol.
    Fill-Rect $Graphics (New-Color 186 207 207) 17 46 47 12
    Fill-Rect $Graphics (New-Color 205 220 216) 26 37 28 13
    Fill-Ellipse $Graphics (New-Color 239 184 67) 121 36 22 22
    for ($i = 0; $i -lt 5; $i++) {
        $ry = 64 + (($Frame * 3 + $i * 11) % 35)
        Fill-Rect $Graphics (New-Color 111 183 207) (22 + $i * 9) $ry 2 7
    }

    # Territorio y suelo por capas.
    Fill-Rect $Graphics (New-Color 66 126 63) 13 224 62 16
    Fill-Rect $Graphics (New-Color 111 79 47) 13 240 62 18
    Fill-Rect $Graphics (New-Color 148 105 62) 13 258 62 18
    Fill-Rect $Graphics (New-Color 188 145 82) 13 276 62 13

    # Cobertura: árboles como señal de paisaje y uso de suelo.
    foreach ($tx in 111, 137, 160) {
        Fill-Rect $Graphics (New-Color 92 62 41) ($tx - 2) 257 5 31
        Fill-Rect $Graphics (New-Color 50 111 60) ($tx - 12) (229 + $pulse) 25 18
        Fill-Rect $Graphics (New-Color 63 132 66) ($tx - 8) (219 + $pulse) 17 16
    }

    # El cultivo central conecta las cuatro fuentes.
    Draw-CornPlant $Graphics 90 195 76 (New-Color 92 167 67) (New-Color 54 132 58)
    foreach ($dot in 0..7) {
        $color = if ((($Frame + $dot) % 8) -lt 4) { New-Color 238 187 72 } else { New-Color 86 139 111 }
        Fill-Rect $Graphics $color (73 + $dot * 4) 109 2 2
        Fill-Rect $Graphics $color (73 + $dot * 4) 211 2 2
    }
}

function Draw-CyclesFrame($Graphics, [int]$Frame, [int]$Total) {
    $active = [int](3 * $Frame / [Math]::Max(1, $Total)) % 3
    $panelWidth = 60
    $skies = @((New-Color 84 126 159), (New-Color 99 171 191), (New-Color 139 182 177))
    $grounds = @((New-Color 103 73 45), (New-Color 65 105 50), (New-Color 79 92 48))
    for ($panel = 0; $panel -lt 3; $panel++) {
        $x0 = $panel * $panelWidth
        Fill-Rect $Graphics $skies[$panel] $x0 0 $panelWidth 205
        Fill-Rect $Graphics $grounds[$panel] $x0 205 $panelWidth 115
        $sunSize = if ($panel -eq $active) { 18 } else { 12 }
        Fill-Ellipse $Graphics (New-Color 242 188 70) ($x0 + 32 - [int]($sunSize / 2)) 50 $sunSize $sunSize
        $heightBase = @(38, 69, 54)[$panel]
        foreach ($offset in 12, 31, 50) {
            $height = $heightBase + $(if ($panel -eq $active) { 8 } else { 0 })
            Draw-CornPlant $Graphics ($x0 + $offset) 284 $height (New-Color 82 151 62) (New-Color 55 124 57)
        }
        if ($panel -eq $active) {
            Fill-Rect $Graphics (New-Color 239 188 70) ($x0 + 3) 8 54 3
            Fill-Rect $Graphics (New-Color 239 188 70) ($x0 + 3) 309 54 3
        }
    }
}

function Draw-ConcentrationFrame($Graphics, [int]$Frame, [int]$Total) {
    Fill-Rect $Graphics (New-Color 19 52 54) 0 0 $BaseWidth $BaseHeight
    Fill-Rect $Graphics (New-Color 73 91 49) 0 210 $BaseWidth 110
    # Dos silos reciben la mayor parte de los granos.
    foreach ($sx in 37, 113) {
        Fill-Rect $Graphics (New-Color 191 167 115) $sx 172 31 104
        Fill-Rect $Graphics (New-Color 224 202 146) ($sx + 4) 164 23 12
        Fill-Rect $Graphics (New-Color 109 76 47) ($sx + 12) 246 8 30
    }
    for ($i = 0; $i -lt 24; $i++) {
        $phase = ($Frame * 3 + $i * 13) % 170
        $startX = 8 + (($i * 29) % 164)
        $targetX = if ($i % 2 -eq 0) { 52 } else { 128 }
        $t = $phase / 169.0
        $x = [int]($startX + ($targetX - $startX) * $t)
        $y = [int](52 + 112 * $t)
        Fill-Rect $Graphics (New-Color 238 184 63) $x $y 3 5
    }
    Fill-Rect $Graphics (New-Color 109 139 68) 0 292 $BaseWidth 28
}

function Draw-WebFrame($Graphics, [int]$Frame, [int]$Total) {
    Fill-Rect $Graphics (New-Color 12 42 39) 0 0 $BaseWidth $BaseHeight
    # Teléfono con una versión pixelada de la historia web.
    Fill-Rect $Graphics (New-Color 28 31 31) 34 32 112 242
    Fill-Rect $Graphics (New-Color 235 228 207) 40 43 100 216
    Fill-Rect $Graphics (New-Color 19 68 57) 40 43 100 39
    Fill-Rect $Graphics (New-Color 239 184 70) 47 51 36 5
    Fill-Rect $Graphics (New-Color 239 184 70) 47 61 67 4
    Fill-Rect $Graphics (New-Color 97 151 95) 48 96 84 47
    Fill-Polygon $Graphics (New-Color 79 116 98) @(
        @(48, 132), @(60, 112), @(72, 125), @(88, 105), @(104, 128), @(119, 110), @(132, 125), @(132, 143), @(48, 143)
    )
    Fill-Polygon $Graphics (New-Color 50 109 70) @(
        @(48, 137), @(63, 122), @(77, 135), @(94, 116), @(109, 138), @(124, 124), @(132, 133), @(132, 143), @(48, 143)
    )
    Fill-Rect $Graphics (New-Color 211 99 70) 48 154 38 32
    Fill-Rect $Graphics (New-Color 112 164 180) 94 154 38 32
    Fill-Rect $Graphics (New-Color 55 104 80) 48 198 84 8
    Fill-Rect $Graphics (New-Color 110 137 119) 48 214 68 5
    Fill-Rect $Graphics (New-Color 110 137 119) 48 225 78 5

    $t = $Frame / [double]([Math]::Max(1, $Total - 1))
    $cx = [int](155 - 58 * $t)
    $cy = [int](286 - 91 * $t)
    Fill-Polygon $Graphics (New-Color 246 246 225) @(
        @($cx, $cy), @(($cx + 12), ($cy + 7)), @(($cx + 6), ($cy + 10)), @(($cx + 3), ($cy + 18))
    )
    if ($t -gt 0.75) {
        Fill-Rect $Graphics (New-Color 239 184 70) 88 191 18 2
        Fill-Rect $Graphics (New-Color 239 184 70) 96 183 2 18
    }
}

function New-PixelGif([string]$Name, [scriptblock]$Drawer) {
    $tempRoot = [IO.Path]::GetFullPath([IO.Path]::GetTempPath())
    $frameDir = Join-Path $tempRoot ("agro_pixel_" + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $frameDir | Out-Null
    try {
        for ($frame = 0; $frame -lt $Frames; $frame++) {
            $bitmap = [System.Drawing.Bitmap]::new(
                $BaseWidth, $BaseHeight,
                [System.Drawing.Imaging.PixelFormat]::Format24bppRgb
            )
            $graphics = [System.Drawing.Graphics]::FromImage($bitmap)
            try {
                $graphics.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::None
                $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
                & $Drawer $graphics $frame $Frames
                $path = Join-Path $frameDir ("frame_{0:D3}.png" -f $frame)
                Save-UpscaledFrame $bitmap $path
            } finally {
                $graphics.Dispose()
                $bitmap.Dispose()
            }
        }

        $output = Join-Path $OutputDir "$Name.gif"
        $pattern = Join-Path $frameDir 'frame_%03d.png'
        $filter = '[0:v]split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle'
        & $FfmpegPath -y -hide_banner -loglevel error -framerate $Fps -i $pattern `
            -filter_complex $filter -loop 0 $output
        if ($LASTEXITCODE -ne 0) { throw "FFmpeg no pudo crear $output" }
        Write-Output "Generado: $output"
    } finally {
        $resolved = [IO.Path]::GetFullPath($frameDir)
        if (-not $resolved.StartsWith($tempRoot, [StringComparison]::OrdinalIgnoreCase)) {
            throw "Ruta temporal inesperada: $resolved"
        }
        if (Test-Path -LiteralPath $resolved) {
            Remove-Item -LiteralPath $resolved -Recurse -Force
        }
    }
}

$animations = [ordered]@{
    gancho_campo_pixel = ${function:Draw-HookFrame}
    escala_mexico_pixel = ${function:Draw-MexicoFrame}
    fuentes_datos_pixel = ${function:Draw-SourcesFrame}
    ciclos_agricolas_pixel = ${function:Draw-CyclesFrame}
    concentracion_produccion_pixel = ${function:Draw-ConcentrationFrame}
    lluvia_cultivo_pixel = ${function:Draw-RainFrame}
    crecimiento_cultivo_pixel = ${function:Draw-GrowthFrame}
    sequia_cultivo_pixel = ${function:Draw-DroughtFrame}
    visita_web_pixel = ${function:Draw-WebFrame}
}

$selected = if ($Only.Count -gt 0) { $Only } else { @($animations.Keys) }
foreach ($name in $selected) {
    if (-not $animations.Contains($name)) {
        throw "Animación desconocida: $name"
    }
    New-PixelGif $name $animations[$name]
}

Write-Output "Listo: $($selected.Count) GIF, $Frames cuadros, $Fps FPS, ${Width}x${Height}px."
