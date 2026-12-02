param([Parameter(Mandatory=$true)][string]$Target)

Write-Host "[1] ICMP sweep (sid 9000001)";  ping -n 15 $Target | Out-Null
Write-Host "[2] SYN scan (sid 9000002)";    nmap -sS -p 1-200 -T4 $Target | Out-Null
Write-Host "[3] Web SQLi (sid 9000020)";    curl.exe -s "http://${Target}:8000/?id=1%20UNION%20SELECT%201,2" | Out-Null
Write-Host "[4] Web XSS (sid 9000022)";     curl.exe -s "http://${Target}:8000/?q=<script>alert(1)</script>" | Out-Null
Write-Host "[5] Traversal (sid 9000023)";   curl.exe -s --path-as-is "http://${Target}:8000/../../etc/passwd" | Out-Null
Write-Host "[6] Scanner UA (sid 9000024)";  curl.exe -s -A "sqlmap/1.7" "http://${Target}:8000/" | Out-Null
Write-Host "Done. Check fast.log on the Kali VM."
