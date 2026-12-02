param([string]$Target)
if (-not $Target) { Write-Host "Usage: .\attack_tests_win7.ps1 <ip_kali>"; exit }

function Send-Http([string]$Path, [string]$UA) {
    try {
        $c = New-Object System.Net.Sockets.TcpClient
        $c.Connect($Target, 8000)
        $s = $c.GetStream()
        $req = "GET $Path HTTP/1.1`r`nHost: $Target`r`nUser-Agent: $UA`r`nConnection: close`r`n`r`n"
        $b = [Text.Encoding]::ASCII.GetBytes($req)
        $s.Write($b, 0, $b.Length)
        $buf = New-Object byte[] 4096
        $null = $s.Read($buf, 0, $buf.Length)
        $c.Close()
    } catch { Write-Host "   (connexion impossible : IP peut-etre deja bloquee)" }
}

$ua = "Mozilla/5.0"
Write-Host "[1] ICMP sweep (sid 9000001)";  ping -n 15 $Target | Out-Null
Write-Host "[2] SYN scan (sid 9000002)"
if (Get-Command nmap -ErrorAction SilentlyContinue) { nmap -sT -p 1-200 $Target | Out-Null }
else { Write-Host "   nmap absent : etape ignoree" }
Write-Host "[3] Web SQLi (sid 9000020)";    Send-Http "/?id=1%20UNION%20SELECT%201,2" $ua
Write-Host "[4] Web XSS (sid 9000022)";     Send-Http "/?q=<script>alert(1)</script>" $ua
Write-Host "[5] Traversal (sid 9000023)";   Send-Http "/../../etc/passwd" $ua
Write-Host "[6] Scanner UA (sid 9000024)";  Send-Http "/" "sqlmap/1.7"
Write-Host "Termine. Verifie fast.log sur Kali."