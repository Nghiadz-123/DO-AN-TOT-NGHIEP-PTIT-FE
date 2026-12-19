# Áp kbktcn_password_policy.json vào KBKTCN_ATS_WEB_v1.0.xlsx bằng Excel (COM): giữ định dạng, data validation,
# công thức; Excel tính lại cột "Mã trường hợp kiểm thử" khi lưu (utils/kbktcn.py đọc giá trị đã tính).
# Chạy 1 lần: hàng TC mới được thêm ngay sau hàng có dữ liệu cuối cùng của sheet.
param(
    [string]$Workbook = (Join-Path $PSScriptRoot '..\KBKTCN_ATS_WEB_v1.0.xlsx'),
    [string]$Changes = (Join-Path $PSScriptRoot 'kbktcn_password_policy.json')
)
$ErrorActionPreference = 'Stop'
$data = Get-Content -Raw -Encoding UTF8 $Changes | ConvertFrom-Json
$path = (Resolve-Path $Workbook).Path

$xl = New-Object -ComObject Excel.Application
$xl.Visible = $false
$xl.DisplayAlerts = $false
try {
    $wb = $xl.Workbooks.Open($path, 0, $false)
    $xl.Calculation = -4105  # xlCalculationAutomatic

    function Find-TcRow($ws, [string]$id) {
        $last = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
        for ($r = 12; $r -le $last; $r++) {
            if ([string]$ws.Cells.Item($r, 1).Text -eq $id) { return $r }
        }
        throw "Không tìm thấy $id trong sheet $($ws.Name)"
    }

    function Last-DataRow($ws) {
        $r = $ws.Cells.Item($ws.Rows.Count, 4).End(-4162).Row  # xlUp trên cột D (Kết quả mong muốn)
        return $r
    }

    foreach ($e in $data.edits) {
        $ws = $wb.Worksheets.Item($e.sheet)
        $row = Find-TcRow $ws $e.id
        foreach ($p in $e.cells.PSObject.Properties) {
            $ws.Range("$($p.Name)$row").Value2 = [string]$p.Value
        }
        Write-Output "sửa $($e.id) (hàng $row)"
    }

    foreach ($n in $data.new) {
        $ws = $wb.Worksheets.Item($n.sheet)
        $r = (Last-DataRow $ws) + 1
        $ws.Rows($n.heading_src).Copy($ws.Rows($r)) | Out-Null
        $ws.Range("B$r").Value2 = [string]$n.heading
        Write-Output "[$($n.sheet)] tiêu đề nhóm '$($n.heading)' tại hàng $r"
        foreach ($tc in $n.rows) {
            $r++
            $ws.Rows($n.row_src).Copy($ws.Rows($r)) | Out-Null
            if ($ws.Range("B$r").MergeCells) { $ws.Range("B$r").MergeArea.UnMerge() }
            $ws.Range("E${r}:M$r").ClearContents() | Out-Null
            $ws.Range("B$r").Value2 = [string]$tc.B
            $ws.Range("C$r").Value2 = [string]$tc.C
            $ws.Range("D$r").Value2 = [string]$tc.D
            $ws.Rows($r).AutoFit() | Out-Null
        }
        $xl.Calculate()
        $first = $r - $n.rows.Count + 1
        Write-Output ("  TC mới: {0} .. {1}" -f $ws.Cells.Item($first, 1).Text, $ws.Cells.Item($r, 1).Text)
    }

    $xl.CalculateFull()
    $wb.Save()
    $wb.Close($false)
} finally {
    $xl.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl) | Out-Null
}
