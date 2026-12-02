from docx import Document
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from copy import deepcopy
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
import re,ast,json
ref=next(Path('output/documents').glob('115*.docx')); d=Document(ref)
old=Document(next(Path('C:/Users/shuha/Downloads/114590451_py_iteration2').glob('115*.docx')))
members=[p.text.split() for p in old.paragraphs[11:17]]; roles=[[c.text.strip() for c in r.cells] for r in old.tables[1].rows[1:]]
body=d._element.body; ends=[x for x in body if x.tag==qn('w:p') and x.xpath('./w:pPr/w:sectPr')]+[body.sectPr]
assert len(ends)==23
tabex=deepcopy(d.tables[21]._tbl.tblPr)
ps=d.paragraphs
def font(r,size,b=False):
 r.font.name='Times New Roman';r.font.size=Pt(size);r.bold=b;r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'標楷體');return r
def at(el):ends[page-1].addprevious(el)
def txt(s,size=12,b=False,space=6,before=0,center=False):
 q=d.add_paragraph();at(q._p);q.paragraph_format.space_before=Pt(before);q.paragraph_format.space_after=Pt(space);q.paragraph_format.line_spacing=1.18
 if center:q.alignment=1
 font(q.add_run(s),size,b);return q
def H(s):return txt(s,18,True,10,8)
def h(s):return txt(s,15,True,7,7)
def sub(s):return txt(s,13,True,5,5)
def link(q,label,url):
 hl=OxmlElement('w:hyperlink');hl.set(qn('r:id'),d.part.relate_to(url,RT.HYPERLINK,is_external=True))
 r=q.add_run(label);font(r,11);r.underline=True;hl.append(r._r);q._p.append(hl)
def tbl(cols,rows,widths=None,size=11):
 t=d.add_table(rows=0,cols=len(cols));at(t._tbl);t.style='Table Grid';t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.autofit=False
 widths=widths or [1]*len(cols)
 w=min(480,d.sections[page-1].page_width.pt-d.sections[page-1].left_margin.pt-d.sections[page-1].right_margin.pt-3)
 for c,x in zip(t.columns,widths):c.width=Pt(w*x/sum(widths))
 for i,row in enumerate([cols]+rows):
  rr=t.add_row();rr._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
  for c,x,wd in zip(rr.cells,row,widths):
   c.width=Pt(w*wd/sum(widths));q=c.paragraphs[0];q.paragraph_format.space_before=Pt(3);q.paragraph_format.space_after=Pt(3);q.paragraph_format.line_spacing=1.05;font(q.add_run(str(x)),size,i==0)
 return t
def diagram(labels,kind):
 im=Image.new('RGB',(1200,580),'white');dr=ImageDraw.Draw(im);ft=ImageFont.truetype('C:/Windows/Fonts/kaiu.ttf',31)
 def box(x,y,w,ht,t,ellipse=False):
  (dr.ellipse if ellipse else dr.rectangle)((x,y,x+w,y+ht),outline='black',width=3);dr.multiline_text((x+w/2,y+ht/2),t,font=ft,fill='black',anchor='mm',align='center',spacing=7)
 if kind==0:
  for j,(actor,a,b) in enumerate(labels):
   x=25+j*590;box(x+110,35,325,74,actor)
   for k,z in enumerate([a,b]):
    y=188+k*160;dr.line((x+70,75,x+110,75),fill='black',width=3);dr.line((x+70,75,x+70,y+50,x+103,y+50),fill='black',width=3);box(x+103,y,410,100,z,True)
 else:
  box(345,15,510,85,labels[0]);dr.line((600,100,600,150),fill='black',width=3)
  for i,(a,b) in enumerate(labels[1:]):
   x=15+i*395;mid=x+187;dr.line((600,150,mid,150,mid,200),fill='black',width=3);box(x,200,375,95,a);dr.line((mid,295,mid,352),fill='black',width=3);box(x,352,375,140,b)
 out=BytesIO();im.save(out,'PNG');out.seek(0);q=txt('',space=0,center=True);q.add_run().add_picture(out,width=Pt(430))
# Keep original cover, contents, page sections and footers.
for el in list(body)[list(body).index(ends[1])+1:]:
 if el not in ends:body.remove(el)
for i in [25,]:
 for r in ps[i].runs:r.text=r.text.replace('Vesrion','Version')
for t in d.tables[:2]:t._tbl.getparent().remove(t._tbl)
ps[4].paragraph_format.space_after=Pt(140)
for line in members:
 q=ps[6].insert_paragraph_before();q.alignment=1;q.paragraph_format.space_after=Pt(1);font(q.add_run('　'.join(line)),13)
ps[6].paragraph_format.space_before=Pt(35)
ps[8].runs[0].text='2026/11/21'
page=3
H('1 簡介 (Introduction)');h('1.1 目標 (Purpose)')
txt('本次迭代將上一版規劃的活動與教室配置（F4）、課程篩選與可行性檢查（F5）接入選單，並透過資料儲存與回歸測試（F6）驗證跨模組操作。學生可在加選前查詢限制，活動管理員可在登記活動前確認場地容量、設備與時段。')
h('1.2 系統名稱 (Identification)');txt(old.paragraphs[36].text.strip());txt('Campus Course Registration and Timetable Planning System')
h('1.3 概觀 (Overview)');txt('Iteration 2 已建立課程、學生、教室與選課紀錄的共用資料來源。本版讓活動加入同一份資料：建立、報名及取消活動後，指定週的課表及場地查詢能反映異動。查詢候選課程或檢查單門課程時不會寫入選課紀錄，學生確認後才由加選選單辦理。')
txt('本版使用 Python 命令列介面及五份 UTF-8 JSON 檔。回歸測試涵蓋 F1～F6；活動參加者的個人行程衝突、學生刪除關聯及整份選課方案的限制彙總仍待處理。F7～F11 屬後續迭代。')
page=4
H('2 系統 (System)');h('2.1 系統描述 (System Description)');txt('學生使用選單 3、4、6 完成選課、課表與篩選操作；管理活動的人員使用選單 5 安排場地。角色代表操作職責，系統目前以本機選單提供服務。')
sub('2.1.1 使用案例模型 (Use Case Model)');diagram([('活動管理員','查詢場地與限制','建立、異動或取消活動'),('學生','報名活動及查看課表','篩選、檢查及加選課程')],0);txt('圖一、Iteration 3 使用案例模型',11,center=True)
sub('F4 Use Case 描述：新增活動');txt('Use Case ID：UC-F4-01　　主要參與者：活動管理員\n目的：為活動安排合適教室，並將活動保存供後續報名。\n前置條件：能載入五份系統資料，且可取得當次操作的節次鐘點。\n觸發事件：從主選單 5 進入「新增活動」。')
page=5
sub('後置條件 (Postcondition)');txt('成功時，活動以 scheduled 狀態寫入 activities.json，初始參加者清單為空。失敗時保留原資料。')
sub('主要成功流程 (Main Success Scenario)');txt('1. 管理員輸入活動代號、名稱、日期、起訖時間、人數、教室及設備需求。\n2. 提供十二節的實際鐘點，系統將每週課程與當日活動放在同一時間尺度比較。\n3. 核對代號、教室容量及設備，並檢查教室是否已有課程或活動。\n4. 驗證通過後儲存活動，再更新當次操作中的資料。\n5. 學生報名後，可在該週個人課表查看活動。')
sub('替代流程 (Alternative / Exception Flow)');txt('3a. 若教室有衝突，回報原因。管理員可用「篩選教室」比較其他場地。\n3b. 若所需設備未登錄，該教室無法通過設備檢查。\n4a. 若存檔失敗，回報錯誤並保留磁碟與記憶體原狀。')
sub('輸入與預期輸出 (Input / Output)');txt('示例：建立 20 人的讀書會，教室容量為 20，無設備需求且當日無占用。預期活動可加入。若相同教室在該時間已有排定活動，則拒絕新增。')
sub('F5 Use Case 描述：加選前檢查');txt('學生輸入希望課程、必修、禁排時段與偏好星期。系統排除不合條件的候選並標示偏好，再接受單門可行性或指定清單學分檢查。需要保存選課時，另由主選單 3 辦理。')
page=6
sub('2.1.2 系統架構圖 (System Architecture Diagram)');diagram(['main.py　選單、輸入與顯示',('活動與教室配置','activities\nscheduling'),('選課及課表查詢','course_filter、conflicts\ntimetable'),('共用資料讀寫','system_data、storage\ndata/*.json')],1);txt('圖二、系統架構與模組分工',11,center=True)
h('2.2 系統資料 (System Data)');sub('2.2.1 資料格式 (Data Format)')
tbl(['資料檔','欄位與用途'],[('students／courses','學生學分上限、課程學分、名額、教室與每週時段。'),('classrooms','教室代號及容量；正式資料目前未登錄設備。'),('enrollments','學生與課程的關聯。由紀錄推算已選課程、修課人數及學分。'),('activities','活動日期、起訖鐘點、容量、教室、設備、參加者與狀態。')],[1,3]);txt('正式資料含 20 門課、15 名學生、5 間教室；活動及選課紀錄起始為空。十項活動模擬採獨立測資。')
page=7
H('3 軟體設計 (Software Design)');h('3.1 函式功能介面 (Functionality Interface)')
tbl(['項目','說明'],[('函式名稱','add_activity(activity, data, period_times)'),('功能描述','驗證擬辦活動及場地條件，建立更新後的活動清單。'),('輸入','activity 為活動字典；data 是系統資料；period_times 指定十二節鐘點。'),('成功輸出','ok 為 True，data 為新清單；原清單保留。'),('錯誤處理','代號重複、教室不足或時段衝突時回傳 errors。CLI 僅在成功時存檔。')],[1,3])
sub('呼叫範例與 F5 介面');txt('result = add_activity(activity, data, period_times)\nif result["ok"]:\n    updated_activities = result["data"]',11)
tbl(['函式','主要輸入及回傳'],[('filter_courses','以課程、偏好與選課紀錄產生候選，標記必修與偏好星期。'),('check_course_feasibility','學號、課號、資料、限制及可選的 period_times；彙整單門加選限制，不存檔。'),('check_credit_range','指定課程清單與學分上下限，回傳未達或超過限制的原因。')],[1.3,2.5])
repo='https://github.com/han750114/student_manage_sys';base=repo+'/blob/849d9cee415e71588125dd699d615f879297432e/'
q=txt('程式碼連結：');link(q,'活動與教室模組',base+'modules/activities.py');q.add_run('　');link(q,'課程篩選模組',base+'modules/course_filter.py')
page=8
H('4 專案管理 (Project Management)');h('4.1 工作分解表 (Work Breakdown Structure)')
for title,desc in [('1. 需求分析','1.1 從上一輪 F4 草案整理活動、場地、設備及參加者關係。\n1.2 區分學生的禁排時段與偏好星期；前者用於排除，後者用於標示。'),('2. 功能設計','2.1 場地配置沿用共同時間規則，活動以日期及鐘點表達。\n2.2 以 enrollments 計算選課人數及學分，避免重複維護。\n2.3 新增與查詢分開設計，查詢操作不寫入檔案。'),('3. 功能實作','3.1 F4：活動新增、修改、取消、查詢、教室篩選與報名。\n3.2 F5：候選篩選、單門可行性及指定清單的學分上下限。\n3.3 F6：沿用既有儲存介面，先存檔再更新使用中的資料。'),('4. 測試與整合','4.1 單元測試涵蓋容量、設備、時間邊界與儲存錯誤。\n4.2 整合測試串起報名、重啟與課表；另外檢查唯讀查詢及存檔失敗。\n4.3 記錄測試結果、已知限制，以及下輪需確認的關聯處理規則。')]:
 sub(title);txt(desc)
page=9
sub('團隊分工');tbl(['組員','職位','主要角色','階段工作'],[[r[0].split()[-1],r[1],r[2],r[3]] for r in roles],[1,0.85,2,2.7])
txt('表列職責沿用團隊 Iteration 2 報告；本輪可追溯的提交人列於第 4.2 節。',11)
diagram(['Iteration 3　期中整合',('F4 活動與教室','配置及報名\n查詢與取消'),('F5 課程篩選','候選與單門檢查\n清單學分檢查'),('F6 儲存與回歸','存檔及重啟\n錯誤與回復')],1);txt('圖三、Iteration 3 工作分解圖',11,center=True)

page=10
h('4.2 版本控管 (Version Control)');q=txt('Git Repository：');link(q,'han750114 / student_manage_sys',repo)
tbl(['版本','Git 提交作者','工作內容'],[('bd57791／463f52c','t113590029','教室篩選與活動新增、修改及取消。'),('9a97846／b2734fc','t113590029','活動報名及查詢、十項活動模擬。'),('7a3b869','izumi961102-dot','新增 50 項儲存測試。'),('f326c24／b4efafc','pch-33／sliverwolf520','F5 偏好驗證及篩選、F5 測試。'),('849d9ce','Serena Chen','將 F4、F5 接入主選單，作為本報告驗證版本。')],[1.35,1.55,2.3])
h('4.3 專案審查 (Iteration Review)');sub('4.3.1 Iteration 1');txt('系統版本與功能完成表：F1 建立課程與學生管理選單、資料驗證及單檔存檔。選課、活動與篩選功能當時仍待串接。')
sub('需求／設計修改');txt('統一以選課紀錄表達學生與課程的關聯；識別碼建立後不能修改。先檢查輸入，再回傳新資料，避免失敗時改動舊資料。')
sub('自動化測試與 Iteration Review');txt('10 月 17 日的 F1 紀錄列出 35 項回歸測試通過。當時完成基本管理與存檔操作，下輪需讓 F2、F3 沿用相同資料來源，並驗證多項衝突與查詢結果。')
page=11
sub('4.3.2 Iteration 2');txt('F2、F3 接入 F1，完成加選檢查、實際加選、個人課表與空閒查詢。活動依日期加入指定週次；課表統計僅計課程學分。整合版本 bc9d461，10 月 30 日紀錄列出 110 項回歸測試通過。')
tbl(['當時問題','處理與留待下輪事項'],[('選課紀錄與快取欄位不一致','用 enrollments 計算已選課程、學分與名額，彙整多個失敗原因。'),('活動與課程時間格式不同','合用節次鐘點、日期與時間重疊規則，供 F4 延伸使用。'),('活動管理、課程篩選尚待整合','完成 F4 前期分析，下一輪串接 F4、F5、F6 並做回歸。')],[1,2])
sub('4.3.3 Iteration 3');txt('系統版本與功能完成表　｜　期中整合版 849d9ce。以 python main.py 啟動，選單 5 管理活動，選單 6 篩選課程。')
tbl(['測試通過','已完成','開發中','未開始'],[['F1～F3 既有流程','F4／F5 選單整合','F4、F5、F6 整體驗收','F7～F11']])
txt('本輪整合以能否從選單完成操作、存檔後能否重啟讀回，以及資料在失敗時是否完整為主要檢核。活動報名與個人行程、學生刪除關聯等情境的限制，列於第 5.3 節。')
page=12
sub('需求／設計修改');txt('活動建立、修改及教室查詢，即使尚無既有活動也要取得十二節鐘點。F5 增加選用的 period_times 引數，將鐘點傳給 F2。單門可行性與整份清單的學分範圍各自提供檢查。')
sub('Git 與自動化測試');txt('F4／F5 選單整合前的基準為 b4efafc，整合成果在 849d9ce。新增 24 個選單測試，涵蓋活動存檔、重啟、取消後的課表、教室衝突、F5 唯讀及舊呼叫方式。')
sub('Iteration Review');tbl(['審查項目','本輪結論'],[('完成','活動可安排場地、儲存、報名與取消；課程可依偏好篩選並檢查限制。'),('未完成','活動參加者衝突檢查、全方案限制彙整、組員正式驗收。'),('遇到的問題','只檢查教室占用會漏掉參加者行程；刪除學生也可能留下活動參加者的失效參照。'),('下輪改善','先建立重疊、相鄰與刪除後重啟案例，再由團隊決定刪除政策。啟動 F7 前先確認可行課表的判定條件。')],[1,3])
page=13
h('4.4 AI 協作紀錄 (AI Collaboration Record)');sub('4.4.1 Iteration 2 AI 協作紀錄')
tbl(['項目','內容'],[('階段','Iteration 2；F1、F2、F3 資料整合'),('協作主題','選課資料來源與多重限制回報'),('版本與資料','舊版 89b4856；修正與驗證見 10 月 30 日紀錄。')],[1,3])
sub('F2 如何從已選紀錄判斷加選');tbl(['提問重點¹','AI 建議摘要','採納情況與理由','驗證方式與結果'],[['檢查 F2、F3 串接後的資料一致性。','所有檢查讀取同一份 enrollments；彙整每一項拒絕原因。','採用共用選課紀錄，避免缺欄時把已選學分與人數誤算為零。','學生已選 3 學分，再選同時段且已額滿的 3 學分課。應同時回報衝堂、額滿及超過 3 學分上限。']])
sub('F3 如何處理有日期的活動');tbl(['提問重點¹','AI 建議摘要','採納情況與理由','驗證方式與結果'],[['讓個人課表與空閒查詢納入活動。','只投影當週活動，依實際鐘點判斷重疊。','採用指定週及節次鐘點。活動占用時段不算空閒，學分只計課程。','比對當週與其他週、已取消與部分重疊活動，納入 Iteration 2 回歸。']])
txt('¹ 本頁依既有協作紀錄摘要提問；下一頁保留 Iteration 3 的實際提問。',10)
page=14
sub('4.4.2 Iteration 3 AI 協作紀錄');tbl(['項目','內容'],[('階段','Iteration 3；2026/11/13 整合紀錄'),('協作主題','從程式檢視縮小至 F4／F5 主選單整合'),('版本','檢視基準 b4efafc；本報告驗證版本 849d9ce。')],[1,3])
sub('第一輪：檢視目前實作');tbl(['提示詞','AI 建議摘要','採納情況與理由','驗證方式與結果'],[['目前進度到了iteration3 請幫我們看一下程式碼實作上有沒有甚麼問題','指出 F4、F5 缺少選單入口，另有參加者衝突及學生刪除關聯問題。','先整合可操作的功能，記錄需另行決定的關聯政策。','從主程式追到核心呼叫，比對已有函式與使用者可達入口。']])
sub('第二輪：限定整合範圍');tbl(['提示詞','AI 建議摘要','採納情況與理由','驗證方式與結果'],[['先請你幫我將f4 f5整合進main','新增兩個子選單、轉傳節次鐘點，沿用既有存檔流程。','採用既有函式。F5 只查詢；需要加選時仍由 F2 儲存。','新增 24 個整合測試，驗證重啟、儲存失敗與唯讀操作。']])
txt('第二輪改寫原因：第一輪回答涵蓋多個不同層次的缺陷。團隊先指定主選單的交付範圍，讓每個新增入口都有明確的預期結果。')
page=15
h('4.5 程式碼檢視 (Code Review)')
for a,b in [('4.5.1 Iteration 1','F1 檢視發現識別碼可能改變，且修改輸入資料會使失敗操作留下副作用。修正方向為保護識別碼、先驗證再回傳新資料，並測試重複代號與存檔失敗。'),('4.5.2 Iteration 2','F2 使用額外欄位導致與 F1 資料不一致，F3 也需要依指定週解讀活動。整合後的測試改用真實結構的選課紀錄，驗證一筆加選的全部拒絕原因。'),('4.5.3 Iteration 3','F5 接入選單時，檢查器需要把節次鐘點傳入 F2；此項已修正。F4 報名仍可能忽略學生已有課程，刪除已報名學生也可能妨礙重啟。兩項列入待修清單。')]:
 sub(a);txt(b)
sub('非原開發者檢視紀錄');tbl(['欄位','本輪紀錄'],[('受檢版本／範圍','849d9ce；活動報名、學生刪除與 F5 限制。'),('檢視者／日期','待組員依實際執行補入。'),('意見與處置','待填正式審查意見、開發者回應及複驗結果。')],[1,3])

records=[]
def cases(name,lines):
 global records
 rows=[]
 for ln in lines.strip().splitlines():
  mod,fn,F,inp,exp=ln.split('|');path=Path('tests')/(mod+'.py');node=next(n for n in ast.walk(ast.parse(path.read_text(encoding='utf-8-sig'))) if isinstance(n,ast.FunctionDef) and n.name=='test_'+fn);cid=f'TC{len(records)+1:02}';records.append((cid,mod,fn));rows.append((cid,F,inp,exp,base+path.as_posix()+'#L'+str(node.lineno)))
 sub(name);t=tbl(['編號','功能','測試情境與輸入','預期結果'],[r[:4] for r in rows],[0.8,0.6,2.4,2.3])
 for i,r in enumerate(rows,1):
  q=t.cell(i,0).paragraphs[0];q.clear();link(q,r[0],r[4])
page=16
H('5 軟體測試 (Software Testing and Verification)');h('5.1 測試案例設計 (Test Case Design)');txt('從完整回歸選取 30 案，各類 10 案；點選編號可查看該版本的測試原始碼。案例以獨立資料執行。')
cases('正常案例','''
test_f1|course_add_does_not_mutate_input|F1|新增有效課程。|建立新資料，輸入資料不變。
test_f2|add_returns_independent_enrollment_list|F2|執行有效加選。|回傳獨立的選課清單。
test_timetable|course_meeting_several_times|F3|一門課每週有多個時段。|各對應格位顯示該課。
test_timetable|get_cell_returns_course|F3|查詢有課的格位。|取得該節的課程。
test_f4|suitable_room_has_no_errors|F4|教室符合容量、時段與設備。|回傳空的問題清單。
test_f4|cancel_marks_cancelled_without_deleting|F4|取消已建立活動。|標記取消，保留紀錄。
test_f5|mandatory_courses_are_flagged|F5|偏好中列出必修課。|候選清單標記必修。
test_f5|preferred_days_are_marked_not_enforced|F5|指定偏好的上課日。|標示偏好，其他合格課仍保留。
storage_test|normal_save_then_load_round_trip|F6|寫入後重新載入。|讀回相同資料。
test_f4_f5_cli|activity_add_register_restart_and_timetable|F4/F6|新增活動、報名、重啟並查課表。|重新載入後能查到活動。
''')
page=17
cases('邊界案例','''
test_f2|exact_credit_limit_is_allowed|F2|加選後剛好達學分上限。|允許加選。
test_f2|last_seat_is_allowed|F2|課程只剩一個名額。|允許使用最後名額。
test_f2|adjacent_activity_end_does_not_conflict|F2|活動結束與課程開始相接。|不判為重疊。
test_f2|multiple_meetings_count_course_credits_once|F2|同一門課分多節上課。|學分只計一次。
test_f4|capacity_exactly_equal_is_allowed|F4|活動人數等於教室容量。|容量檢查通過。
test_f4|touching_activity_is_not_a_clash|F4|兩活動時間起訖相接。|教室仍可用。
test_f5|credit_total_exactly_equals_min|F5|學分恰達下限。|清單通過學分檢查。
test_f5|credit_total_exactly_equals_max|F5|學分恰達上限。|清單通過學分檢查。
storage_test|boundary_load_empty_list|F6|載入合法的空清單。|成功讀取空資料。
storage_test|boundary_load_single_record|F6|載入僅一筆紀錄。|傳回該筆資料。
''')
cases('錯誤與衝突案例','''
test_f1|course_update_cannot_change_id|F1|修改時嘗試改課號。|拒絕變更識別碼。
test_f2|enrollments_drive_all_three_restrictions|F2|同時觸發額滿、超學分與衝堂。|回報三種限制。
test_f2|duplicate_selection_is_rejected_without_changes|F2|再次加選同一門課。|拒絕且保留原資料。
test_f4|room_too_small|F4|教室容量不足。|回報容量不符。
''')
page=18
cases('錯誤與衝突案例（續）','''
test_f4|register_duplicate|F4|同一學生重複報名。|拒絕重複登記。
test_f4|add_room_clash_is_rejected|F4|建立活動時教室已被占用。|拒絕新增活動。
test_f5|feasibility_rejects_unavailable_slot|F5|課程落在學生禁排時段。|回報單門課程不可行。
test_f5|feasibility_rejects_full_course|F5|檢查一門額滿的課程。|回報額滿。
storage_test|error_load_malformed_json|F6|讀取損毀的 JSON。|回報讀取錯誤。
test_f4_f5_cli|activity_save_failure_preserves_disk_and_session|F4/F6|活動修改時模擬寫入失敗。|磁碟與當次資料維持原值。
''')
h('5.2 測試報告 (Test Report)');txt('執行版本：849d9ce　　複驗日期：2026/11/21')
tbl(['測試類型','通過案例','失敗案例','通過數'],[['正常','TC01～TC10','無','10／10'],['邊界','TC11～TC20','無','10／10'],['錯誤／衝突','TC21～TC30','無','10／10'],['代表案例合計','TC01～TC30','無','30／30']],[1.4,2,1.1,1])
txt('標準探索：python -m unittest discover -s tests -v，共 235 項通過。\n擴大探索：python -m unittest discover -s tests -p "*test*.py"，共 285 項通過，已含標準探索與 storage_test.py 的 50 項。')
page=19
h('5.3 缺陷紀錄 (Defect Records)');txt('依實際影響列出已修正與仍開放的項目。待修項目的預期結果可作為下次回歸條件。')
def defects(rows):tbl(['編號','功能','缺陷','重現步驟','預期結果','狀態'],rows,[0.85,.68,1.6,2.05,1.75,1.05],10.5)
defects([('I2-01','F2','缺欄補零，低估選課限制。','設定學生已選課程、另一門課已滿且衝堂，再檢查加選。','從 enrollments 得出三項拒絕原因。','已修正；TC22'),('I3-01','F5','單門檢查漏傳節次鐘點。','有排定活動時由 F5 檢查課程。','沿用 F2 比對活動時段。','已修正；CLI 測試'),('I3-02','F4','報名未完整比對參加者行程。','學生上課期間報名在其他教室舉辦的活動。','拒絕重疊行程；相鄰時段允許。','待修'),('I3-03','F1/F4','刪除學生後，活動可能留有無效學號。','先報名、刪除學生，再重新啟動。','資料引用維持有效且可重啟。','刪除政策待決議')])
page=20
sub('缺陷紀錄（續）');defects([('I3-04','F5','單門檢查未套用自訂學分上限。','輸入低於學生原上限的 max_credits，再檢查課程。','依雙方確認的限制判斷。','待修'),('I3-05','F4/F5','核心函式對異常輸入處理不足。','直接傳入錯誤型別的設備、參加者或混合型別偏好。','回報可讀的錯誤原因。','待修'),('I3-06','F5','缺少整份方案的限制彙總。','安排同時缺必修且學分不足的選課方案。','可一次核對所有未滿足條件。','待補'),('I3-07','F6','標準探索漏掉 50 項儲存測試。','執行 unittest 預設探索及擴大探索，比較總數。','日常回歸可執行全部測試。','已有擴大探索指令')])
page=21
H('詞彙表 Glossary');tbl(['詞彙','本系統的用法'],[('選課紀錄（enrollments）','記錄學生與課程的關聯。已選門數、總學分與剩餘名額由這些紀錄推得。'),('節次鐘點（period_times）','當次操作使用的節次起訖時間，讓每週課程與指定日期的活動可以比對。'),('候選課程','通過篩選的替代選項；尚須核對整份課表是否可行。'),('原子存檔','單一 JSON 資料檔先寫入暫存檔，成功後再替換原檔。'),('回歸測試','版本異動後重跑既有案例，確認原先已驗證的行為仍符合預期。')],[1,2.4])
page=22
H('參考 References')
txt('團隊文件');txt('1. 校園選課與課表規劃系統，Iteration 2 系統需求設計規格書，2026/10/31。成員資料、分工與迭代銜接依據。\n2. 系統需求設計規格書 V3.0（課程範例），2026/11/18。封面、目錄、圖表與紀錄格式依據。')
sub('專案規格與驗證紀錄')
for a,b in [('專案說明與各功能進度','README.md'),('資料結構與關聯','docs/data_model.md'),('F4／F5 介面、操作與已知限制','docs/f4_f5_interfaces.md'),('Iteration 2 修正紀錄','docs/records/2026-10-30-iteration2-review.md'),('Iteration 3 AI 整合紀錄','docs/records/2026-11-13-f4-f5-cli-integration.md'),('自動化測試計畫與分類','tests/README.md')]:
 link(txt(''),a,base+b)
page=23
H('附錄 Appendix');sub('A　重現活動與課表整合流程');txt('在專案根目錄執行下列測試。測試使用暫存資料，會實際建立活動、報名、重新載入及查詢課表，另核對存檔失敗時資料是否一致。')
txt('python -m unittest tests.test_f4_f5_cli -v');txt('若要人工展示，可在獨立測資副本啟動 python main.py，從主選單 5 建立活動並報名，重新啟動後由主選單 4 查詢活動所在週。')
sub('B　影片 I 的驗證案例');txt('S1 已選 C1，S2 已選 C2，C2 只有一個名額。兩門課各 3 學分且都在星期一第 1 節，S1 上限為 3 學分。S1 加選 C2 時，預期回報額滿、超過上限及衝堂。TC22 對應這組限制的核心測試。')
sub('C　團隊附件');txt('Iteration 3 實體會議照片與出席、非原開發者審查簽核、個人工作紀錄與影片連結，由團隊依本輪實際紀錄附上。')
d.core_properties.title='校園選課與課表規劃系統 系統需求設計規格書 V3.0';d.core_properties.author='、'.join(m[0] for m in members)
d.save('output/documents/校園選課與課表規劃系統_Iteration3_V3.0.docx')

