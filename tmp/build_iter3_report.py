from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import ast,json
d=Document(); sec=d.sections[0]; sec.page_width=Cm(21);sec.page_height=Cm(29.7);sec.left_margin=sec.right_margin=Cm(2.35);sec.top_margin=Cm(2.2);sec.bottom_margin=Cm(2)
for sty,size in [('Normal',11),('Title',26),('Heading 1',20),('Heading 2',15)]:
 s=d.styles[sty];s.font.name='Calibri';s.font.size=Pt(size);s.font.color.rgb=RGBColor.from_string('172E40');s.element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'微軟正黑體')
n=d.styles['Normal'];n.paragraph_format.space_after=Pt(5);n.paragraph_format.line_spacing=1.18
sec.different_first_page_header_footer=True
foot=sec.footer.paragraphs[0];foot.alignment=2;foot.add_run('Iteration 3　｜　');f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');foot._p.append(f)
def p(t):return d.add_paragraph(t)
def h(t):d.add_heading(t,2)
def pg(t):d.add_page_break();d.add_heading(t,1)
def tb(headers,rows,widths=None):
 t=d.add_table(rows=0,cols=len(headers));t.style='Table Grid';t.autofit=False
 if widths:
  for col,w in zip(t.columns,widths):col.width=Cm(w)
 for i,row in enumerate([headers]+rows):
  r=t.add_row();pr=r._tr.get_or_add_trPr();pr.append(OxmlElement('w:cantSplit'))
  for j,(cell,txt) in enumerate(zip(r.cells,row)):
   if widths:cell.width=Cm(widths[j])
   pp=cell.paragraphs[0];pp.paragraph_format.space_before=Pt(3);pp.paragraph_format.space_after=Pt(3);pp.paragraph_format.line_spacing=1.1
   rr=pp.add_run(str(txt));rr.font.size=Pt(10.5)
   if not i:
    rr.bold=True;sh=OxmlElement('w:shd');sh.set(qn('w:fill'),'DFEAF0');cell._tc.get_or_add_tcPr().append(sh)
 return t
def center(t,style=None):
 pp=d.add_paragraph(t,style);pp.alignment=1;return pp
q=center('學生選課與校園規劃系統','Title');q.paragraph_format.space_before=Pt(88)
center('系統需求設計規格書','Title');center('Software Requirements Specification / Software Design Document')
q=center('Iteration 3　期中團隊報告');q.paragraph_format.space_before=Pt(42)
center('活動與教室配置　・　課程篩選　・　整合與儲存')
q=center('組別與五位成員姓名／學號　［由團隊填寫］');q.paragraph_format.space_before=Pt(68)
center('程式版本　849d9ce　　　報告整理日　2026/11/21')
pg('目錄　Table of Contents')
entries=[('1　簡介','目標、系統名稱與功能進度'),('2　系統','使用案例、系統架構與資料格式'),('3　軟體設計','函式介面與資料處理'),('4　專案管理','工作分解、角色與版本控管'),('4.3　專案審查','Iteration 1～3 與下一輪改善'),('4.4–4.5　協作與檢視','AI 協作、驗證與同儕審查'),('5　軟體測試','案例設計與回歸測試報告'),('5.3　缺陷紀錄','問題、影響與修正後的驗證條件'),('詞彙表、參考與附錄','依據、操作步驟與繳交附件')]
tb(['章節','內容','頁'],[(a,b,i) for i,(a,b) in enumerate(entries,3)],[5.1,9.7,1.4])
pg('1　簡介　Introduction')
h('1.1　目標');p('學生加選課程前，需要知道課程是否額滿、學分是否超過上限，以及課程與活動是否撞期。活動承辦者也需要能容納參加者、設備足夠且有空檔的教室。本次迭代將這兩種操作接入既有的命令列系統。')
h('1.2　系統名稱');p('學生選課與校園規劃系統。以 Python 命令列介面操作，資料儲存在本機 JSON 檔。')
h('1.3　概觀與期中功能進度')
tb(['功能','進度及可操作內容'],[('F1　基本資料','課程與學生新增、修改、刪除、查詢，已通過相關回歸。'),('F2　選課檢查','依選課紀錄核對學分、名額與時段，支援只檢查及加選存檔。'),('F3　課表查詢','依學生與指定週查詢課程、活動、連續空閒及統計。'),('F4　活動與教室','已整合活動管理、報名及教室篩選。參加者行程衝突仍待補。'),('F5　課程篩選','已整合候選清單、單門可行性與清單學分檢查，整份方案的限制說明待補。'),('F6　儲存與測試','已實作 JSON 載入、單檔原子存檔與回歸測試，期中整體驗收待完成。'),('F7～F11','最佳課表搜尋、演算法比較、移動路徑、動態事件與 AI 品質改善，列入後續迭代。')],[4.1,12.1])
pg('2　系統　System')
h('2.1.1　使用案例模型');tb(['角色及目的','主要流程','例外或結果'],[('承辦者安排活動','選單 5 → 查找教室 → 輸入日期、時間、人數與設備 → 新增活動。','教室被占用時列出原因。成功存檔後，可重新啟動查詢。'),('學生選課前評估','選單 6 → 篩選候選 → 指定一門課檢查。若決定加選，轉選單 3。','必修未入選時提示；偏好星期僅標示。通過檢查不會增加選課紀錄。'),('學生查詢課表','活動報名後，從選單 4 查該週課表。','已取消活動保留歷史紀錄，在課表與教室占用檢查中排除。')],[3.2,6.4,6.6])
h('2.1.2　系統架構');p('使用者 → main.py（輸入與顯示）→ activities 或 course_filter（規則）→ 回傳結果。F5 單門檢查沿用 F2；活動與課表共用 scheduling 的時間換算。需儲存的操作由選單交給 storage，成功後才更新本次操作中的資料。')
h('2.2　系統資料與格式')
rows=[]
for key,detail in [('students','學生代號、姓名、系所、學分上限'),('courses','課號、學分、教師、名額、教室與每週時段'),('classrooms','教室代號及容量。現有正式資料未填設備。'),('enrollments','學生與課程的關聯；用來推算課程人數及學生已選學分。'),('activities','日期、起訖時間、教室、人數、參加者、設備與狀態。')]:
 rows.append((key+'.json',len(json.loads(Path('data',key+'.json').read_text(encoding='utf-8-sig'))),detail))
tb(['資料檔','筆數','欄位或用途'],rows,[3.8,1.4,11])
pg('3　軟體設計　Software Design')
h('3.1　函式功能介面')
tb(['函式','輸入與處理','輸出或錯誤'],[('find_available_classrooms','輸入擬辦活動、教室清單、系統資料與各節時間。逐間核對容量、設備、課程與活動。','提供可用教室及不合格原因，供使用者選擇。'),('add_activity／update_activity','輸入活動或異動欄位及共享資料。修改時重新檢查教室條件。','回傳 ok、data、errors；成功才進入存檔流程。'),('register_participant','輸入活動代號、學號與資料。檢查對象、狀態、重複報名與名額。','成功更新參加清單；額滿或重複則拒絕。'),('filter_courses','依希望／必修課號、禁排時段、偏好星期及選課紀錄篩選。','列出候選與標示；非法偏好可回報錯誤。'),('check_course_feasibility','學號、課號、資料、限制與選用的 period_times。呼叫 F2，再核對禁排時段。','回傳是否可行與原因。查詢不會存檔。'),('check_credit_range','指定課程清單及學分上下限。將各課學分加總後比對。','回傳原因清單，符合時為空清單。')],[4.7,6.4,5.1])
h('3.2　與上一版的介面差異');p('第一筆活動建立前，資料庫沒有排定活動，但核對教室是否與課程撞期仍需節次鐘點。因此新增、修改及查教室會要求輸入 12 節時間。F5 透過可省略的 period_times 傳給 F2，既有無活動情境仍可使用原本的四個參數。')
p('兩時段僅在實際重疊時衝突。前一時段結束恰等於下一時段開始，可以銜接。測試使用合成鐘點，實際操作時由使用者提供。')
pg('4　專案管理　Project Management')
h('4.1　工作分解與分工');p('本輪把交付拆成教室判斷、活動生命週期、選課限制、資料保存與整合驗證。下表的 A～E 沿用作業角色，實際提交者另列於版本紀錄。')
tb(['任務／主要角色','產出與驗證方式'],[('A　系統整合','串接選單 5、6；驗證重啟、存檔失敗與唯讀查詢。'),('B　需求與資料','維護五份 JSON 的關聯，核對資料格式與刪除學生的影響。'),('C　衝突與篩選','實作篩選與單門檢查，沿用 F2 確認名額、學分與時段。'),('D　課表與活動','管理活動及教室，檢查取消活動後能釋出教室。'),('E　測試與品質','彙整正常、邊界、衝突案例及已知缺陷，追蹤同儕檢視。')],[4.5,11.7])
h('4.2　版本控管');tb(['Git 版本','提交作者','可追溯變更'],[('bc9d461','Serena Chen','前一輪整合基準。'),('bd57791／463f52c','t113590029','教室篩選及活動新增、取消、修改。'),('9a97846／b2734fc','t113590029','報名與查詢、十項活動模擬。'),('7a3b869','izumi961102-dot','加入 50 個儲存測試。'),('f326c24','pch-33','課程偏好驗證及篩選。'),('b4efafc','sliverwolf520','F5 測試版本，當時仍待主程式整合。'),('849d9ce','Serena Chen','本報告核對的整合版，主選單已包含 F4、F5。')],[4,4,8.2])
pg('4.3　專案審查　Iteration Review')
h('4.3.1　Iteration 1');p('完成課程與學生管理、基本格式驗證、資料讀寫及主選單。10 月 17 日的開發紀錄列出 35 項回歸測試通過，並確立以選課紀錄維護學生與課程的關聯。')
h('4.3.2　Iteration 2');p('F2 改由選課紀錄計算已選課程、學分與人數；F3 依指定週顯示有日期的活動。10 月 30 日的整合紀錄列出 110 項測試通過，並保留跨午夜與校曆規則的限制。')
h('4.3.3　Iteration 3')
tb(['審查問題','本輪結果'],[('完成什麼','F4 開放六項操作，活動異動可存檔。F5 開放三種唯讀檢查。F6 沿用五份 JSON，整合測試驗證成功與失敗兩種存檔結果。'),('未完成什麼','學生報名活動時仍可能與既有行程衝突。F5 缺少整份方案的限制彙總；同儕審查與正式驗收尚待紀錄。'),('遇到什麼問題','F5 原先未將節次鐘點傳給 F2，已有活動時無法正確檢查。標準測試探索也會漏掉檔名結尾為 _test.py 的儲存測試。'),('下輪如何改善','先補參加者時間衝突及刪除關聯的失敗案例；由團隊確認刪除規則，再修正程式。啟動 F7 前，先確認學分限制與課表可行性的判定一致。')],[3.8,12.4])
pg('4.4　AI 協作與程式碼檢視')
h('4.4.1　Iteration 2 的選課案例');p('舊版 F2 遇到缺漏欄位時補零或空清單。測試設定 S1 已選 C1，C2 唯一名額已由 S2 使用；兩課各 3 學分且同在週一第 1 節，S1 的上限為 3 學分。舊讀法顯示選課成功。從 enrollments 核對時，會拒絕加選，同時列出額滿、超過學分上限及衝堂。這個對照支持讀取選課紀錄的建議；缺欄補零的原始提議者仍須以對話原文確認。')
h('4.4.2　Iteration 3 的兩輪協作')
tb(['實際提問','建議、決定與驗證'],[('「目前進度到了iteration3 請幫我們看一下程式碼實作上有沒有甚麼問題」','先檢查各模組如何串接。發現 F4、F5 雖已有核心函式，使用者仍無法從主選單操作；也發現參加者衝突檢查不足。'),('「先請你幫我將f4 f5整合進main」','第二輪把範圍縮小到可執行的操作流程。加入子選單、傳遞節次時間並沿用存檔流程，以 24 個整合案例核對。其他核心問題另列缺陷。')],[6.4,9.8])
h('4.5　程式碼檢視');p('Iteration 1 的檢查處理了可修改識別碼與輸入資料被意外改動等問題；Iteration 2 處理了選課來源不一致和課表忽略活動；Iteration 3 的檢查確認了活動、偏好與儲存邊界。詳細缺陷見 5.3。')
p('組員檢視紀錄待補：由非原開發者填寫姓名、日期、受檢版本、發現、修正或保留理由，以及複驗結果。')
pg('5　軟體測試與驗證')
h('5.1　測試案例設計');p('測試以 unittest 直接呼叫核心函式，選單與存檔案例使用獨立測資。以下選取本輪具代表性的測試，名稱以 tests/ 內的方法為準。')
tb(['類別','測試方法（省略 test_ 前綴）','觀察結果'],[('正常','activity_add_register_restart_and_timetable','新增及報名後重啟，指定週課表可查到活動。'),('正常','preferred_days_are_marked_not_enforced','偏好星期會標記，仍保留其他合格課程。'),('邊界','capacity_exactly_equal_is_allowed','活動人數等於教室容量時可使用。'),('邊界','touching_activity_is_not_a_clash','兩活動時間首尾相接，可以使用同一教室。'),('邊界','credit_total_exactly_equals_max','總學分等於最高限制時通過。'),('錯誤','activity_save_failure_preserves_disk_and_session','模擬存檔失敗後，磁碟與本次資料均維持原值。'),('衝突','f5_feasibility_reports_activity_room_conflict','課程與活動占用同一教室時，回報衝突。')],[2,7.2,7])
h('5.2　測試報告');p('2026/11/21 在版本 849d9ce 執行以下兩次探索。第二列已包含第一列，兩次數量不可相加。')
tb(['執行指令','結果'],[('python -m unittest discover -s tests -v','235 項，全數通過'),("python -m unittest discover -s tests -p '*test*.py'",'285 項，全數通過')],[11,5.2])
p('差額為 storage_test.py 的 50 項。tests/README.md 另列可逐項追溯的 35 例子集：正常 11、邊界 10、錯誤／衝突 14，符合三類各至少 10 例的數量要求。十項活動模擬見 test_f4_simulation.py。')
pg('5.3　缺陷紀錄　Defect Records')
tb(['項目與狀態','觸發條件與影響','修正或驗證條件'],[('D01　已修正','排定活動存在時，F5 未將節次時間帶入 F2。','新增選用參數；測試涵蓋活動教室衝突及既有呼叫。'),('D02　待修','學生已在上課或參加另一活動，仍可能報名重疊活動。','新增報名與異動時的行程檢查；涵蓋重疊及首尾相接。'),('D03　待決議','刪除已報名學生會留下活動內的無效學號，影響下次載入。','團隊先決定拒絕刪除或同步清理，再測試重啟與存檔失敗。'),('D04　待修','F5 單門檢查依學生資料的上限，自訂 max_credits 未生效。','設定低於學生上限的自訂值，檢查加入後的總學分。'),('D05　待修','直接呼叫核心函式時，混合型別偏好、異常設備或參加者資料可能造成例外。','對異常型別與非法星期／節次逐一驗證，回傳可讀原因。'),('D06　待補','各自通過單門或清單學分檢查，尚無法一次取得完整方案的所有失敗原因。','同時設定缺必修與學分不足的方案，核對原因是否列全。'),('D07　待整理','標準探索略過 50 個儲存測試。','目前使用擴大探索。更名後應核對標準探索的總數。')],[3.1,6.45,6.65])
p('資料限制：現有五間教室僅登錄代號與容量。有設備需求時可能查無符合的教室；須由團隊取得實際清單後補登。')
pg('詞彙表、參考與附錄')
h('詞彙表　Glossary');p('選課紀錄（enrollments）記錄哪位學生選了哪門課。節次鐘點（period_times）把每週節次換成活動可比對的實際時間。原子存檔指單份資料檔在成功寫入後才替換舊檔。')
h('參考資料　References');p('README.md、docs/requirements.md、docs/data_model.md：作業規格、角色及資料格式。docs/f4_f5_interfaces.md：選單、函式介面、已知限制與整合結果。')
p('docs/records/ 下的 2026-10-17-f1-cli-review.md、2026-10-30-iteration2-review.md、2026-11-13-f4-f5-cli-integration.md：各輪實作與 AI 協作紀錄。tests/README.md 和 tests/：分類對照與可執行案例。')
h('附錄 A　重現期中展示');p('在專案根目錄執行 python main.py。用測試用的資料副本進入選單 5，建立活動並報名，重新啟動後從選單 4 查該週課表。再從選單 6 篩選候選、檢查單門可行性；需要正式加選時回到選單 3。自動重現活動建立至重啟流程，可執行 python -m unittest tests.test_f4_f5_cli -v。')
h('附錄 B　團隊繳交附件');p('待組員補入五位成員姓名、學號與個人工作紀錄；另附實際會議出席、日期與照片、非原開發者的 Review、影片 I 連結與原始對話佐證。影片 I 如引用未採用的 AI 建議，請附對應原句及團隊的驗證結果。')
d.core_properties.title='學生選課與校園規劃系統 Iteration 3 系統需求設計規格書'
d.save('output/documents/Iteration3_系統需求設計與團隊報告.docx')
