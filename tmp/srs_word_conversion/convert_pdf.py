"""Convert the supplied PDF to editable DOCX using task-local dependencies."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'vendor'))
from pdf2docx import Converter

source = Path(r'C:\Users\shuha\Downloads\1151PD_SRSSDD (1).pdf')
output = HERE.parents[1] / 'output' / 'documents' / '1151PD_SRSSDD_Word版.docx'
output.parent.mkdir(parents=True, exist_ok=True)
converter = Converter(str(source))
try:
    converter.convert(str(output), multi_processing=False)
finally:
    converter.close()
print(output)
