from pathlib import Path
import json,re,html
f=next(Path('C:/Users/shuha/.codex/sessions/2026/11/13').glob('*01a1d539*.jsonl'))
items=[]
for l in f.open(encoding='utf8'):
 e=json.loads(l);v=e.get('payload',{})
 if e.get('type')!='response_item' or v.get('type')!='message' or v.get('role') not in ['user','assistant'] or v.get('recipient') not in [None,'all']:continue
 s='\n'.join(x.get('text','') for x in v.get('content',[]) if x.get('type') in ['input_text','output_text']).strip()
 if s:items.append((e['ordinal'],v['role'],v.get('channel'),s,e['timestamp']))
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from datetime import datetime,timedelta
d=Document();sec=d.sections[0];sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=Cm(2.1);sec.top_margin=sec.bottom_margin=Cm(1.75)
for name,sz in [('Normal',10.8),('Title',23),('Heading 1',17),('Heading 2',13)]:
 st=d.styles[name];st.font.name='Calibri';st.font.size=Pt(sz);st.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微軟正黑體');st.font.color.rgb=RGBColor.from_string('1C3443')
d.styles['Normal'].paragraph_format.space_after=Pt(4)
d.styles['Normal'].paragraph_format.line_spacing=1.12
out=Path('output/documents/I-1至I-7_報告分工與簡報製作對話紀錄.docx')
footer=sec.footer.paragraphs[0];footer.alignment=2;footer.add_run('I-1～I-7　對話紀錄　｜　');field=OxmlElement('w:fldSimple');field.set(qn('w:instr'),'PAGE');footer._p.append(field)
def link(p,label,url):
 if url.startswith('/C:') or url.startswith('C:'):
  url=Path(url.lstrip('/')).as_uri()
 h=OxmlElement('w:hyperlink');h.set(qn('r:id'),d.part.relate_to(url,RT.HYPERLINK,is_external=True));r=p.add_run(label);r.underline=True;r.font.color.rgb=RGBColor.from_string('236378');h.append(r._r);p._p.append(h)
def inline(p,s):
 for part in re.split(r'(\[[^\]]+\]\((?:<[^>]*>|[^)]*)\)|\*\*.+?\*\*|`[^`]+`)',s):
  if part.startswith('[') and '](' in part:
   a,b=part[1:-1].split('](',1);link(p,a,b.strip('<>'))
  elif part.startswith('**') and part.endswith('**'):p.add_run(part[2:-2]).bold=True
  else:p.add_run(part.strip('`') if part.startswith('`') else part)
def render(s):
 lines=s.splitlines();i=0
 while i<len(lines):
  x=lines[i].strip();i+=1
  if not x or x.startswith((':::','---','```')):continue
  if x.startswith('|'):
   a=[x]
   while i<len(lines) and lines[i].strip().startswith('|'):a.append(lines[i].strip());i+=1
   rows=[v[1:-1].split('|') for v in a if not re.fullmatch(r'[|\s:\-]+',v)]
   t=d.add_table(rows=0,cols=len(rows[0]));t.style='Table Grid'
   for j,row in enumerate(rows):
    tr=t.add_row();tr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
    for cell,val in zip(tr.cells,row):
     pp=cell.paragraphs[0];inline(pp,val.strip());pp.paragraph_format.space_after=Pt(2)
     if j==0:
      sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'DCEBEF');cell._tc.get_or_add_tcPr().append(sh)
   continue
  if x.startswith(':codex-file-citation'):
   path=re.search(r'path="([^"]+)"',x).group(1);link(d.add_paragraph(),Path(path).name,path);continue
  p=d.add_paragraph();inline(p,x.lstrip('#').strip() if x.startswith('#') else x)
  if x.startswith('#') or (x.startswith('**') and x.endswith('**') and len(x)<80):p.paragraph_format.keep_with_next=True
turns=[(165,192,'選定案例與七項報告要求'),(209,221,'規劃簡報內容與報告時間'),(238,245,'確認五人按 I-1～I-7 分工'),(252,333,'製作分工與準備指南 PDF'),(348,353,'依 I-5 四頁簡報撰寫講稿'),(962,1034,'依 I-5 製作 I-4 簡報'),(1041,1080,'調整 I-4 版面與一分鐘講稿'),(1088,1103,'新增獨立封面'),(1110,1120,'匯出四頁 PNG')]
d.add_paragraph('I-1～I-7 報告分工與簡報製作對話紀錄','Title')
d.add_paragraph('2026 年 11 月 13 日、11 月 21 日　｜　共 9 輪')
d.add_paragraph('依對話順序收錄提問、進度回覆與正式回覆。第 2 輪進行中，團隊補充按 I-1～I-7 分工的要求，接續於第 3 輪。原回覆中的示例、當時尚待查證的事項及後續修訂均照原意保留。')
d.add_heading('對話索引',2)
for i,(_,__,title) in enumerate(turns,1):d.add_paragraph(f'{i:02}　{title}')
d.add_paragraph('附錄　兩輪提問共用的 I-5 簡報附件（4 張）')
for ix,(a,b,title) in enumerate(turns,1):
 msgs=[j for j in items if a<=j[0]<=b and (j[0]==a or j[1]=='assistant')]
 d.add_page_break();d.add_heading(f'{ix:02}　{title}',1)
 day=(datetime.fromisoformat(msgs[0][-1].replace('Z','+00:00'))+timedelta(hours=8)).strftime('%Y/%m/%d')
 d.add_paragraph(day+'　｜　台灣時間')
 for k,r,c,s,t in msgs:
  key='我的提問' if r=='user' else ('AI 回覆' if k==b and ix!=2 else 'AI 進度回覆')
  d.add_heading(key,2)
  if '# Files mentioned' in s:
   d.add_paragraph('附件：1.png、2.png、3.png、4.png（見附錄）')
   s=s.split('## My request:',1)[1].split('<image name=',1)[0]
  render(html.unescape(s.split('<oai-mem-citation>')[0]).strip())
d.add_page_break();d.add_heading('附錄　I-5 簡報原圖',1)
for i in range(1,5):
 if i==3:d.add_page_break()
 d.add_paragraph(f'{i}.png');d.add_picture(str(Path('C:/Users/shuha/Downloads/I-5_AI建議的驗證')/f'{i}.png'),width=Cm(16.3))
d.save(out)
print(len(turns),out.stat().st_size)

