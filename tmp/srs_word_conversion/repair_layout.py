"""Repair PDF conversion pagination, TOC and complex diagram fidelity."""
from pathlib import Path
import re
import shutil

from docx import Document
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_ROW_HEIGHT_RULE
import pypdfium2 as pdfium
from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUTPUT = ROOT / 'output/documents/1151PD_SRSSDD_Word版.docx'
RAW = HERE / 'converted-original.docx'
if not RAW.exists():
    shutil.copyfile(OUTPUT, RAW)
doc = Document(RAW)
groups = [[]]
for element in list(doc.element.body):
    if element.tag == qn('w:sectPr'):
        break
    groups[-1].append(element)
    if element.tag == qn('w:p') and element.find('.//' + qn('w:sectPr')) is not None:
        groups.append([])
assert len(groups) == 23


def text(element):
    return ''.join(node.text or '' for node in element.findall('.//' + qn('w:t')))


def remove(element):
    parent = element.getparent()
    if parent is not None:
        parent.remove(element)


def font(run, size=11, bold=False):
    run.font.name = 'Times New Roman'
    run.font.size = Pt(size)
    run.bold = bold
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn('w:eastAsia'), '標楷體')


for index in range(1, len(groups)):
    label = 'i' if index == 1 else str(index - 1)
    matching = [e for e in groups[index] if e.tag == qn('w:p') and text(e).strip() == label]
    if matching:
        assert len(matching) == 1, (index, label, len(matching))
        remove(matching[0])
    else:
        # Page 6 was merged into the preceding body paragraph by the converter.
        nodes = [n for e in groups[index] for n in e.findall('.//' + qn('w:t'))
                 if (n.text or '').strip()]
        assert nodes[-1].text.strip() == label, (index, label, nodes[-1].text)
        nodes[-1].text = ''
    section = doc.sections[index]
    section.footer.is_linked_to_previous = False
    section.footer_distance = Pt(14)
    footer = section.footer.paragraphs[0]
    footer.clear()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.paragraph_format.space_before = Pt(0)
    footer.paragraph_format.space_after = Pt(0)
    font(footer.add_run(label), 10)

# The converter flattened the whole TOC into one paragraph. Rebuild editable rows.
toc_section = groups[1]
anchor = next(e for e in toc_section if e.find('.//' + qn('w:sectPr')) is not None)
for element in toc_section:
    if element is not anchor:
        remove(element)
source = PdfReader(r'C:\Users\shuha\Downloads\1151PD_SRSSDD (1).pdf')


def before_anchor(anchor, content, size=11, bold=False):
    element = OxmlElement('w:p')
    anchor.addprevious(element)
    paragraph = Paragraph(element, doc)
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    paragraph.paragraph_format.line_spacing = Pt(16.5)
    font(paragraph.add_run(content), size, bold)
    return paragraph


title = before_anchor(anchor, '目錄 (Table of Contents)', 15, True)
title.paragraph_format.space_before = Pt(30)
title.paragraph_format.space_after = Pt(5)
toc_width = doc.sections[1].page_width.pt - doc.sections[1].left_margin.pt - doc.sections[1].right_margin.pt
for line in source.pages[1].extract_text().splitlines():
    match = re.match(r'^(.*?)\s*\.{3,}\s*(\d+)\s*$', line.strip())
    if not match:
        continue
    label, number = match.groups()
    label = re.sub(r'\s+', ' ', label).strip()
    number_prefix = re.match(r'^(\d+(?:\.\d+)*)', label)
    level = number_prefix.group(1).count('.') if number_prefix else 0
    para = before_anchor(anchor, label + '\t' + number, 10.5, level == 0)
    para.paragraph_format.left_indent = Pt(level * 13)
    para.paragraph_format.tab_stops.add_tab_stop(Pt(toc_width),
                                               WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)

# Keep complex source diagrams complete as images, retaining surrounding text/tables.
pdf = pdfium.PdfDocument(r'C:\Users\shuha\Downloads\1151PD_SRSSDD (1).pdf')
regions = {3: (45, 316, 545, 596), 5: (50, 94, 555, 356), 8: (48, 334, 579, 755)}
images = {}
for index, bounds in regions.items():
    page = pdf[index].render(scale=3).to_pil().convert('RGB')
    image = page.crop(tuple(round(v * 3) for v in bounds))
    path = HERE / f'diagram-{index + 1}.png'
    image.save(path)
    images[index] = path
    # The leading paragraph also contains VML word-art labels and shapes.
    leading = next(e for e in groups[index] if e.tag == qn('w:p'))
    Paragraph(leading, doc).clear()
    for element in groups[index]:
        for drawing in list(element.findall('.//' + qn('w:drawing'))):
            remove(drawing)

# Diagram labels had also been detected as borderless tables. Remove those copies.
for element in groups[3]:
    if element.tag == qn('w:tbl'):
        remove(element)
for element in groups[5]:
    if element.tag == qn('w:p') and text(element).startswith('圖二'):
        break
    if element.tag == qn('w:tbl'):
        remove(element)


def insert_picture(paragraph, index, width):
    paragraph.clear()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fmt = paragraph.paragraph_format
    fmt.space_before = Pt(6)
    fmt.space_after = Pt(0)
    fmt.line_spacing = 1.0
    paragraph.add_run().add_picture(str(images[index]), width=Pt(width))


paras = [Paragraph(e, doc) for e in groups[3] if e.getparent() is not None and e.tag == qn('w:p')]
descriptor = next(p for p in paras if p.text.startswith('與學生資料管理'))
descriptor.paragraph_format.space_after = Pt(6)
image_para = next(p for p in paras[paras.index(descriptor) + 1:] if not p.text)
insert_picture(image_para, 3, 480)
caption = next(p for p in paras if p.text.startswith('圖一'))
caption.paragraph_format.space_before = Pt(6)

paras = [Paragraph(e, doc) for e in groups[5] if e.getparent() is not None and e.tag == qn('w:p')]
descriptor = next(p for p in paras if p.text.startswith('2.1.2'))
descriptor.paragraph_format.space_after = Pt(6)
image_para = next(p for p in paras[paras.index(descriptor) + 1:] if not p.text)
insert_picture(image_para, 5, 490)
caption = next(p for p in paras if p.text.startswith('圖二'))
caption.paragraph_format.space_before = Pt(6)

elements = [e for e in groups[8] if e.getparent() is not None]
root = next(e for e in elements if e.tag == qn('w:p') and text(e).strip() == '課程與學生資料管理')
root_index = elements.index(root)
for element in elements[root_index + 1:]:
    if element.find('.//' + qn('w:sectPr')) is None:
        remove(element)
picture_para = Paragraph(root, doc)
insert_picture(picture_para, 8, 495)
picture_para.paragraph_format.space_before = Pt(46)

# The source page number on page 6 was merged into the final prose paragraph.
last_prose = next(Paragraph(e, doc) for e in reversed(groups[7])
                  if e.getparent() is not None and e.tag == qn('w:p') and text(e).strip())
last_prose.clear()
font(last_prose.add_run('人：吳OO、卓OO。'), 11)
last_prose.paragraph_format.space_before = Pt(4)
last_prose.paragraph_format.space_after = Pt(0)
last_prose.paragraph_format.line_spacing = 1.0

# All native tables need flexible row heights to avoid clipping wrapped text.
for table in doc.tables:
    for row in table.rows:
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST

doc.save(OUTPUT)
print('Repaired:', OUTPUT)
