# =============================================================================
#  SoulDJ - Instalador para Windows
#  https://github.com/Rojopelos/souldj
#
#  Uso rápido (PowerShell):
#    irm https://raw.githubusercontent.com/Rojopelos/souldj/main/installer/instalar.ps1 | iex
#  o doble clic en instalar.bat
# =============================================================================

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Repo        = "Rojopelos/souldj"
$Branch      = "main"
$SockseekRepo = "fiso64/sockseek"

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

# ----------------------------------------------------------------- utilidades
function Find-Python {
    foreach ($c in @(@("py", "-3"), @("python"))) {
        try {
            $exe = $c[0]; $args2 = @($c | Select-Object -Skip 1)
            $v = & $exe @args2 --version 2>&1
            if ($LASTEXITCODE -eq 0 -and "$v" -match "Python 3") { return ,$c }
        } catch {}
    }
    return $null
}

function Find-Claude {
    $cmd = Get-Command claude -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    $p = Join-Path $env:USERPROFILE ".local\bin\claude.exe"
    if (Test-Path $p) { return $p }
    return $null
}

function Refresh-Path {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}

# ----------------------------------------------------------------- ventana
$form = New-Object System.Windows.Forms.Form
$form.Text = "Instalar SoulDJ"
$form.Size = New-Object System.Drawing.Size(640, 720)
$form.StartPosition = "CenterScreen"
$form.FormBorderStyle = "FixedDialog"
$form.MaximizeBox = $false
$form.BackColor = [System.Drawing.Color]::FromArgb(26, 31, 38)
$form.ForeColor = [System.Drawing.Color]::FromArgb(230, 233, 238)
$form.Font = New-Object System.Drawing.Font("Segoe UI", 9.5)

$y = 15
$title = New-Object System.Windows.Forms.Label
$title.Text = "SoulDJ · descargas de Soulseek para DJs"
$title.Font = New-Object System.Drawing.Font("Segoe UI", 14, [System.Drawing.FontStyle]::Bold)
$title.ForeColor = [System.Drawing.Color]::FromArgb(79, 179, 255)
$title.Location = New-Object System.Drawing.Point(20, $y); $title.AutoSize = $true
$form.Controls.Add($title); $y += 40

$lblDir = New-Object System.Windows.Forms.Label
$lblDir.Text = "Carpeta de instalación:"; $lblDir.Location = New-Object System.Drawing.Point(20, $y); $lblDir.AutoSize = $true
$form.Controls.Add($lblDir); $y += 22
$txtDir = New-Object System.Windows.Forms.TextBox
$txtDir.Text = "C:\SOULSEEK"; $txtDir.Location = New-Object System.Drawing.Point(20, $y); $txtDir.Width = 470
$form.Controls.Add($txtDir)
$btnDir = New-Object System.Windows.Forms.Button
$btnDir.Text = "Examinar…"; $btnDir.Location = New-Object System.Drawing.Point(500, ($y - 1)); $btnDir.Width = 100
$btnDir.FlatStyle = "Flat"
$btnDir.Add_Click({
    $d = New-Object System.Windows.Forms.FolderBrowserDialog
    $d.SelectedPath = $txtDir.Text
    if ($d.ShowDialog() -eq "OK") { $txtDir.Text = $d.SelectedPath }
})
$form.Controls.Add($btnDir); $y += 38

$checks = [ordered]@{}
function Add-Check($key, $text, $checked = $true) {
    $cb = New-Object System.Windows.Forms.CheckBox
    $cb.Text = $text; $cb.Checked = $checked
    $cb.Location = New-Object System.Drawing.Point(20, $script:y); $cb.Width = 590
    $form.Controls.Add($cb); $script:checks[$key] = $cb; $script:y += 26
}
Add-Check "app"      "SoulDJ: descargar o actualizar la app desde GitHub"
Add-Check "sockseek" "Sockseek: motor de descargas de Soulseek (github.com/fiso64/sockseek)"
Add-Check "python"   "Python 3.12, si no está instalado (con winget)"
Add-Check "libs"     "Análisis de BPM y tono (librerías de Python librosa y mutagen)"
Add-Check "claude"   "Claude Code, si no está instalado (para generar listas con IA)"
Add-Check "skill"    "Skill de IA 'souldj-listas' en Claude Code (acceso directo desde la app)"
Add-Check "login"    "Abrir Claude Code al terminar para iniciar sesión" $false
Add-Check "desktop"  "Acceso directo en el escritorio"
Add-Check "run"      "Abrir SoulDJ al terminar"
$y += 8

$grp = New-Object System.Windows.Forms.GroupBox
$grp.Text = "Cuenta de Soulseek (opcional; se guarda solo en tu PC, en sockseek.conf)"
$grp.ForeColor = $form.ForeColor
$grp.Location = New-Object System.Drawing.Point(20, $y); $grp.Size = New-Object System.Drawing.Size(590, 62)
$form.Controls.Add($grp)
$lu = New-Object System.Windows.Forms.Label; $lu.Text = "Usuario"; $lu.Location = New-Object System.Drawing.Point(12, 28); $lu.AutoSize = $true; $grp.Controls.Add($lu)
$txtUser = New-Object System.Windows.Forms.TextBox; $txtUser.Location = New-Object System.Drawing.Point(70, 25); $txtUser.Width = 180; $grp.Controls.Add($txtUser)
$lp = New-Object System.Windows.Forms.Label; $lp.Text = "Contraseña"; $lp.Location = New-Object System.Drawing.Point(270, 28); $lp.AutoSize = $true; $grp.Controls.Add($lp)
$txtPass = New-Object System.Windows.Forms.TextBox; $txtPass.Location = New-Object System.Drawing.Point(345, 25); $txtPass.Width = 180; $txtPass.UseSystemPasswordChar = $true; $grp.Controls.Add($txtPass)
$y += 72

$log = New-Object System.Windows.Forms.TextBox
$log.Multiline = $true; $log.ScrollBars = "Vertical"; $log.ReadOnly = $true
$log.BackColor = [System.Drawing.Color]::FromArgb(13, 16, 20); $log.ForeColor = [System.Drawing.Color]::FromArgb(160, 220, 170)
$log.Font = New-Object System.Drawing.Font("Consolas", 9)
$log.Location = New-Object System.Drawing.Point(20, $y); $log.Size = New-Object System.Drawing.Size(590, 190)
$form.Controls.Add($log); $y += 200

$btn = New-Object System.Windows.Forms.Button
$btn.Text = "Instalar"; $btn.Location = New-Object System.Drawing.Point(470, $y); $btn.Size = New-Object System.Drawing.Size(140, 34)
$btn.BackColor = [System.Drawing.Color]::FromArgb(79, 179, 255); $btn.ForeColor = [System.Drawing.Color]::FromArgb(8, 18, 28)
$btn.FlatStyle = "Flat"; $btn.Font = New-Object System.Drawing.Font("Segoe UI", 10, [System.Drawing.FontStyle]::Bold)
$form.Controls.Add($btn)

function Log($m) {
    $log.AppendText("$m`r`n")
    [System.Windows.Forms.Application]::DoEvents()
}

# ----------------------------------------------------------------- pasos
function Step-App($dir) {
    Log "→ Descargando SoulDJ desde github.com/$Repo…"
    $tmp = Join-Path $env:TEMP ("souldj_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    $zip = Join-Path $tmp "souldj.zip"
    Invoke-WebRequest "https://github.com/$Repo/archive/refs/heads/$Branch.zip" -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $tmp -Force
    $src = Get-ChildItem $tmp -Directory | Where-Object { $_.Name -like "souldj-*" } | Select-Object -First 1
    foreach ($sub in @("app", "listas", "peticiones", "estado")) { New-Item -ItemType Directory -Force -Path (Join-Path $dir $sub) | Out-Null }
    # la app: solo el código (se conservan config.json, estado, logs...)
    Copy-Item (Join-Path $src.FullName "app\app.py") (Join-Path $dir "app\app.py") -Force
    Copy-Item (Join-Path $src.FullName "app\index.html") (Join-Path $dir "app\index.html") -Force
    Copy-Item (Join-Path $src.FullName "iniciar_app.bat") (Join-Path $dir "iniciar_app.bat") -Force
    foreach ($sub in @("skill", "docs")) {
        $s = Join-Path $src.FullName $sub
        if (Test-Path $s) { Copy-Item $s $dir -Recurse -Force }
    }
    # listas de ejemplo, solo si la carpeta listas está vacía
    $ej = Join-Path $src.FullName "ejemplos"
    if ((Test-Path $ej) -and -not (Get-ChildItem (Join-Path $dir "listas") -Filter *.csv)) {
        Copy-Item (Join-Path $ej "*.csv") (Join-Path $dir "listas") -Force
    }
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    Log "  ✔ SoulDJ instalado en $dir"
}

function Step-Sockseek($dir) {
    if (Test-Path (Join-Path $dir "sockseek.exe")) { Log "  ✔ Sockseek ya está instalado (no se toca)"; return }
    Log "→ Buscando la última versión de Sockseek…"
    $rel = Invoke-RestMethod "https://api.github.com/repos/$SockseekRepo/releases/latest" -Headers @{ "User-Agent" = "souldj-installer" }
    $asset = $rel.assets | Where-Object { $_.name -match "win" -and $_.name -match "x64" -and $_.name -match "\.zip$" } | Select-Object -First 1
    if (-not $asset) { $asset = $rel.assets | Where-Object { $_.name -match "win" -and $_.name -match "\.zip$" } | Select-Object -First 1 }
    if (-not $asset) {
        Log "  ✖ No encuentro la versión de Windows en la release $($rel.tag_name). Descárgala a mano: https://github.com/$SockseekRepo/releases"
        return
    }
    Log "  Descargando $($asset.name) ($([math]::Round($asset.size/1MB)) MB)…"
    $tmp = Join-Path $env:TEMP ("sockseek_" + [guid]::NewGuid().ToString("N").Substring(0, 8))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    $zip = Join-Path $tmp $asset.name
    Invoke-WebRequest $asset.browser_download_url -OutFile $zip -UseBasicParsing
    Expand-Archive $zip -DestinationPath $tmp -Force
    $exe = Get-ChildItem $tmp -Recurse -Filter "sockseek.exe" | Select-Object -First 1
    if (-not $exe) { Log "  ✖ El zip no contiene sockseek.exe"; return }
    Copy-Item $exe.FullName (Join-Path $dir "sockseek.exe") -Force
    Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue
    Log "  ✔ Sockseek $($rel.tag_name) instalado"
}

function Step-Conf($dir) {
    $u = $txtUser.Text.Trim(); $p = $txtPass.Text
    $conf = Join-Path $dir "sockseek.conf"
    if ($u -and $p) {
        Set-Content -Path $conf -Value "username = $u`r`npassword = $p" -Encoding ASCII
        Log "  ✔ Cuenta de Soulseek guardada en sockseek.conf"
    } elseif (-not (Test-Path $conf)) {
        Log "  ! Falta la cuenta de Soulseek: crea $conf con 'username = ...' y 'password = ...'"
    }
}

function Step-Python {
    $py = Find-Python
    if ($py) { Log "  ✔ Python encontrado: $(& $py[0] @($py | Select-Object -Skip 1) --version 2>&1)"; return }
    Log "→ Instalando Python 3.12 con winget (puede tardar)…"
    $w = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $w) { Log "  ✖ winget no está disponible. Instala Python desde https://www.python.org/downloads/ marcando 'Add python.exe to PATH'"; return }
    & winget install -e --id Python.Python.3.12 --accept-source-agreements --accept-package-agreements --silent | Out-Null
    Refresh-Path
    if (Find-Python) { Log "  ✔ Python instalado" } else { Log "  ! Python instalado, pero hay que reiniciar Windows o abrir una ventana nueva para usarlo" }
}

function Step-Libs {
    $py = Find-Python
    if (-not $py) { Log "  ✖ Sin Python no se pueden instalar las librerías de análisis"; return }
    Log "→ Instalando librerías de análisis (librosa, mutagen)… puede tardar unos minutos"
    $exe = $py[0]; $a = @($py | Select-Object -Skip 1) + @("-m", "pip", "install", "--user", "--upgrade", "mutagen", "librosa", "soundfile")
    $out = & $exe @a 2>&1
    if ($LASTEXITCODE -eq 0) { Log "  ✔ Librerías instaladas" } else { Log "  ! No se pudieron instalar (la app funciona igual, sin análisis):"; Log ($out | Select-Object -Last 5 | Out-String) }
}

function Step-Claude {
    if (Find-Claude) { Log "  ✔ Claude Code ya está instalado"; return }
    Log "→ Instalando Claude Code (instalador oficial de claude.ai)…"
    $p = Start-Process powershell -ArgumentList "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", "irm https://claude.ai/install.ps1 | iex" -Wait -PassThru -WindowStyle Hidden
    Refresh-Path
    if (Find-Claude) { Log "  ✔ Claude Code instalado" } else { Log "  ! No se pudo verificar. Instálalo a mano: irm https://claude.ai/install.ps1 | iex" }
}

function Step-Skill($dir) {
    $src = Join-Path $dir "skill\souldj-listas"
    if (-not (Test-Path (Join-Path $src "SKILL.md"))) { Log "  ✖ No encuentro la skill en $src (marca también 'SoulDJ')"; return }
    $dst = Join-Path $env:USERPROFILE ".claude\skills\souldj-listas"
    New-Item -ItemType Directory -Force -Path (Split-Path $dst) | Out-Null
    if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
    Copy-Item $src $dst -Recurse -Force
    Log "  ✔ Skill instalada en $dst"
}

function Step-Desktop($dir) {
    $sh = New-Object -ComObject WScript.Shell
    $lnk = $sh.CreateShortcut((Join-Path ([Environment]::GetFolderPath("Desktop")) "Iniciar SoulDJ.lnk"))
    $lnk.TargetPath = Join-Path $dir "iniciar_app.bat"
    $lnk.WorkingDirectory = $dir
    $lnk.WindowStyle = 7   # minimizado: la consola del lanzador no llega a verse
    $ico = Join-Path $dir "app\static\souldj.ico"
    $lnk.IconLocation = if (Test-Path $ico) { $ico } else { "$env:SystemRoot\System32\imageres.dll,103" }
    $lnk.Description = "SoulDJ - descargas de Soulseek para DJs"
    $lnk.Save()
    Log "  ✔ Acceso directo 'SoulDJ' creado en el escritorio"
}

# ----------------------------------------------------------------- instalar
$script:done = $false
$btn.Add_Click({
    if ($script:done) { $form.Close(); return }
    $btn.Enabled = $false
    $dir = $txtDir.Text.Trim()
    try {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
        if ($checks["app"].Checked)      { Step-App $dir }
        if ($checks["sockseek"].Checked) { Step-Sockseek $dir }
        Step-Conf $dir
        if ($checks["python"].Checked)   { Step-Python }
        if ($checks["libs"].Checked)     { Step-Libs }
        if ($checks["claude"].Checked)   { Step-Claude }
        if ($checks["skill"].Checked)    { Step-Skill $dir }
        if ($checks["desktop"].Checked)  { Step-Desktop $dir }
        Log ""
        Log "Instalación terminada."
        if ($checks["login"].Checked -and (Find-Claude)) {
            Log "Se abre Claude Code: inicia sesión con tu cuenta y luego cierra esa ventana."
            Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$dir'; claude"
        }
        if ($checks["run"].Checked -and (Test-Path (Join-Path $dir "iniciar_app.bat"))) {
            Start-Process (Join-Path $dir "iniciar_app.bat") -WorkingDirectory $dir
        }
        $script:done = $true
        $btn.Text = "Cerrar"; $btn.Enabled = $true
    } catch {
        Log "✖ Error: $($_.Exception.Message)"
        $btn.Enabled = $true
    }
})

Log "Elige qué instalar y pulsa Instalar."
Log "Si ya tienes SoulDJ, se actualiza el programa sin tocar tus listas, descargas ni configuración."
[void]$form.ShowDialog()
