param([string]$Template, [string]$OutDocx, [string]$OutPdf, [string]$Json)
# Fills the assignment report template: replaces the italic instruction paragraphs with text and
# Word equations (LaTeX input), fills Table 2 and appends the simulation section.
$ErrorActionPreference = 'Stop'
$data = Get-Content -Raw -Encoding UTF8 $Json | ConvertFrom-Json
Copy-Item $Template $OutDocx -Force
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($OutDocx)
    $targets = @()
    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text
        if ($t.StartsWith('(The duty cycle limit') -or $t.StartsWith('(Calculations must') -or $t.StartsWith('(The results obtained')) {
            $targets += $p
        }
    }
    $keys = @($data.sections.PSObject.Properties.Name)
    if ($targets.Count -ne $keys.Count) { throw "expected $($keys.Count) instruction paragraphs, found $($targets.Count)" }

    for ($k = $targets.Count - 1; $k -ge 0; $k--) {
        $p = $targets[$k]
        $blocks = @($data.sections.($keys[$k]))
        for ($i = 0; $i -lt 3; $i++) {
            $nx = $p.Next()
            if ($nx -ne $null -and $nx.Range.Text -eq "`r" -and $nx.Range.Tables.Count -eq 0) { $nx.Range.Delete() | Out-Null }
        }
        $r = $p.Range
        $r.MoveEnd(1, -1) | Out-Null
        $r.Text = (($blocks | ForEach-Object { $_.s }) -join "`r")
        $r.Font.Italic = 0; $r.Font.Bold = 0
        $r.ParagraphFormat.Alignment = 3
        $pars = $r.Paragraphs
        if ($pars.Count -ne $blocks.Count) { throw "section $($keys[$k]): $($pars.Count) paragraphs vs $($blocks.Count) blocks" }
        for ($i = $blocks.Count; $i -ge 1; $i--) {
            if ($blocks[$i - 1].t -eq 'eq') {
                $pr = $pars.Item($i).Range
                $pr.MoveEnd(1, -1) | Out-Null
                $m = $doc.OMaths.Add($pr)
                $m.OMaths.Item(1).BuildUp()
                $pars.Item($i).Alignment = 1
            }
        }
    }

    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text.Trim()
        if ($t -eq 'RESULTS' -or $t.StartsWith('Table 2.')) { $p.KeepWithNext = -1 }
    }
    $tbl = $doc.Tables.Item(2)
    for ($i = 0; $i -lt $data.table.Count; $i++) { $tbl.Cell($i + 2, 2).Range.Text = $data.table[$i] }
    for ($i = 2; $i -le $tbl.Rows.Count; $i++) { $tbl.Cell($i, 2).Range.Font.Bold = 0 }
    $tbl.Rows.AllowBreakAcrossPages = 0
    for ($i = 1; $i -lt $tbl.Rows.Count; $i++) { $tbl.Rows.Item($i).Range.ParagraphFormat.KeepWithNext = -1 }

    foreach ($b in $data.append) {
        $doc.Content.InsertParagraphAfter()
        $r = $doc.Paragraphs.Last.Range
        $r.Font.Bold = 0; $r.Font.Italic = 0
        $r.ParagraphFormat.KeepWithNext = 0
        switch ($b.t) {
            'h'   { $r.Text = $b.s; $r = $doc.Paragraphs.Last.Range; $r.Font.Bold = 1; $r.ParagraphFormat.Alignment = 0; $r.ParagraphFormat.KeepWithNext = -1 }
            'p'   { $r.Text = $b.s; $r = $doc.Paragraphs.Last.Range; $r.ParagraphFormat.Alignment = 3 }
            'cap' { $r.Text = $b.s; $r = $doc.Paragraphs.Last.Range; $r.Font.Bold = 1; $r.ParagraphFormat.Alignment = 1
                    if ($b.s.StartsWith('Table')) { $r.ParagraphFormat.KeepWithNext = -1 } }
            'img' { $r.ParagraphFormat.Alignment = 1; $r.ParagraphFormat.KeepWithNext = -1
                    $shape = $doc.InlineShapes.AddPicture($b.path, $false, $true, $r)
                    $ratio = $shape.Height / $shape.Width
                    $shape.Width = [single]$b.width; $shape.Height = [single]($b.width * $ratio) }
            'table' {
                $rows = @($b.rows)
                $t2 = $doc.Tables.Add($r, $rows.Count, $rows[0].Count)
                $t2.Borders.Enable = 1
                $t2.Range.Font.Size = 10
                $t2.Range.ParagraphFormat.Alignment = 1
                $t2.Range.ParagraphFormat.SpaceAfter = 0
                for ($i = 0; $i -lt $rows.Count; $i++) {
                    for ($j = 0; $j -lt $rows[$i].Count; $j++) { $t2.Cell($i + 1, $j + 1).Range.Text = $rows[$i][$j] }
                }
                $t2.Rows.Item(1).Range.Font.Bold = 1
                $t2.Rows.AllowBreakAcrossPages = 0
                for ($i = 1; $i -lt $rows.Count; $i++) { $t2.Rows.Item($i).Range.ParagraphFormat.KeepWithNext = -1 }
                $t2.AutoFitBehavior(1); $t2.AutoFitBehavior(2)
            }
        }
    }
    $doc.Save()
    $doc.SaveAs2($OutPdf, 17)
    $doc.Close(0)
    "done: $OutDocx"
}
finally { $word.Quit() }
