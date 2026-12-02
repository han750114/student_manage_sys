$ErrorActionPreference = 'Stop'
$sourcePdf = 'C:\Users\shuha\Downloads\1151PD_SRSSDD (1).pdf'
$workspacePath = 'C:\Users\shuha\OneDrive\Desktop\student_manage_sys'
$outputDirectory = Join-Path $workspacePath 'output\documents'
$qaDirectory = Join-Path $workspacePath 'tmp\srs_word_conversion'
$outputDocx = Join-Path $outputDirectory '1151PD_SRSSDD_Word版.docx'
$renderPdf = Join-Path $qaDirectory 'word-render.pdf'
New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
$word = $null
$document = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    Write-Output 'Opening the source PDF in Word for editable conversion.'
    $document = $word.Documents.Open($sourcePdf, $false, $true, $false)
    Write-Output ('Imported pages: ' + $document.ComputeStatistics(2))
    $document.SaveAs2($outputDocx, 16)
    Write-Output ('Saved DOCX: ' + $outputDocx)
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
