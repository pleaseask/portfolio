# Make the 104 attachment PDF from the site. Run:  powershell -ExecutionPolicy Bypass -File _build\mkpdf.ps1
# Needs: Python 3 with pillow, pymupdf, fonttools; Microsoft Edge; Windows fonts NotoSansTC-VF.ttf and NotoSerifTC-VF.ttf.
# (ASCII only on purpose: Windows PowerShell 5.1 misreads UTF-8 files without BOM.)
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$repo = Split-Path -Parent $here
$work = Join-Path $env:TEMP "portfolio-pdf"
New-Item -ItemType Directory -Force $work | Out-Null
$raw = Join-Path $work "portfolio.pdf"
$start = Get-Date

# 1. print copy of the site: small jpg images, static subset fonts
py -3 "$here\build_pdf.py" $repo "$work\site"
if (-not $?) { "build_pdf.py failed"; exit 1 }

# 2. print with headless Edge (?print=1 shows every page of the site)
$edge = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
$url = "file:///" + ($work -replace '\\','/') + "/site/index.html?print=1"
Start-Process -FilePath $edge -ArgumentList @("--headless=new","--disable-gpu","--no-pdf-header-footer","--user-data-dir=$work\edgeprof","--virtual-time-budget=25000","--print-to-pdf=$raw",$url) -Wait
if (-not (Test-Path $raw) -or (Get-Item $raw).LastWriteTime -lt $start) { "Edge did not write the PDF"; exit 1 }

# 3. set title, recompress, save under the final name next to this script
py -3 "$here\build_pdf.py" --finish $raw $here
