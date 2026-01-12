$base = "http://localhost:5000"
Write-Host "1. Logging in..."
try {
    $login = Invoke-RestMethod -Method Post -Uri "$base/api/auth/login" -ContentType "application/json" -Body '{"username":"admin", "password":"admin123"}'
    $token = $login.access_token
    Write-Host "Login Success! Token obtained."
} catch {
    Write-Host "Login Failed: $_"
    exit 1
}

$headers = @{ Authorization = "Bearer $token" }

Write-Host "`n2. Fetching /api/admin/all-users..."
try {
    $usersResp = Invoke-RestMethod -Method Get -Uri "$base/api/admin/all-users" -Headers $headers
    $users = $usersResp.users
    Write-Host "Success! Found $($users.Count) users."
    if ($users.Count -gt 0) {
        Write-Host "Sample user: $($users[0] | ConvertTo-Json -Depth 1)"
    }
} catch {
    Write-Host "Failed to get users: $_"
    # Print detailed error if possible
    if ($_.Exception.Response) {
        $reader = New-Object System.IO.StreamReader($_.Exception.Response.GetResponseStream())
        Write-Host "Server Message: $($reader.ReadToEnd())"
    }
}

Write-Host "`n3. Fetching /api/admin/stats..."
try {
    $stats = Invoke-RestMethod -Method Get -Uri "$base/api/admin/stats" -Headers $headers
    Write-Host "Stats: $($stats | ConvertTo-Json -Depth 1)"
} catch {
    Write-Host "Failed to get stats: $_"
}
