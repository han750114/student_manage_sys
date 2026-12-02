$ErrorActionPreference = 'Stop'
$workspacePath = 'C:\Users\shuha\OneDrive\Desktop\student_manage_sys'
$inputDocx = Join-Path $workspacePath 'output\documents\1151PD_SRSSDD_Word版.docx'
$renderPdf = Join-Path $workspacePath 'tmp\srs_word_conversion\word-render.pdf'
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $document = $word.Documents.Open($inputDocx, $false, $true, $false)
    $document.ExportAsFixedFormat($renderPdf, 17)
    Write-Output ('Rendered pages: ' + $document.ComputeStatistics(2))
    Write-Output ('QA PDF: ' + $renderPdf)
}
finally {
    if ($null -ne $document) {
        $document.Close(0)
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($document)
    }
    if ($null -ne $word) {
        $word.Quit()
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
