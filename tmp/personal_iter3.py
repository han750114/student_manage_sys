from docx import Document
from pathlib import Path
src=Path('C:/Users/shuha/Downloads/114590451_py_iteration2/Iteration2個人報告及工作紀錄.docx')
d=Document(src)
from docx.shared import Pt
from docx.oxml.ns import qn
from copy import deepcopy
import subprocess
ps=d.paragraphs
def replace(p,text):
 fmt=next((deepcopy(r._r.rPr) for r in p.runs if r._r.rPr is not None),None)
 p.clear()
 r=p.add_run(text)
 if fmt is not None:r._r.insert(0,fmt)
def fill(t,rows):
 while len(t.rows)<len(rows):t._tbl.append(deepcopy(t.rows[-1]._tr))
 for row,vals in zip(t.rows,rows):
  for c,v in zip(row.cells,vals):
   replace(c.paragraphs[0],v)
   for p in c.paragraphs[1:]:c._tc.remove(p._p)
texts={
0:'Iteration3 個人報告及工作紀錄',1:'姓名：陳書涵　　學號：114590451\nGit 作者名稱：Serena Chen\n紀錄範圍：Iteration 3，F4／F5 主程式整合及期中展示\n整合提交日期：2026/11/13　　整理及複驗日期：2026/11/22\n專案名稱：學生選課與校園規劃系統',
3:'上一輪我把 F2 選課與 F3 課表接進主程式。這一輪，組員已經寫好活動管理與課程篩選的核心函式，我負責讓使用者能從同一個主選單操作，並確認哪些動作要存檔、哪些只傳回查詢結果。我的整合提交是 849d9ce。',
4:'新增主選單 5「活動與教室配置」。管理員可以新增、修改、取消、查詢活動、篩選教室；學生可以報名。活動取消後保留紀錄，後續課表不再顯示。',
5:'新增主選單 6「課程篩選與可行性檢查」。將候選篩選、單門檢查與清單學分檢查分成三個操作；學生決定加選時，再從原有選單 3 辦理。',
6:'沿用既有的存檔流程。活動寫入成功後才更新當次資料；另外補上節次鐘點的傳遞，使單門課程檢查可以跟已排定活動比對時間。',
7:'整合提交包含 24 項選單測試與操作文件。期中影片中我負責 I-5「AI 建議的驗證」，用同一組選課資料比較兩種讀法，呈現額滿、超過學分上限與衝堂三項預期結果。',
10:'11 月 22 日在版本 849d9ce 重新執行三組測試。F4／F5 選單整合測試共 24 項通過；標準探索共 235 項通過；將儲存測試一併納入後，共 285 項通過。',
11:'執行指令（於專案根目錄）\npython -B -m unittest tests.test_f4_f5_cli\npython -B -m unittest discover -s tests -v\npython -B -m unittest discover -s tests -p "*test*.py"',
12:'三組數字的範圍有重疊。標準探索使用 test_ 開頭的檔名，會略過 storage_test.py；擴大探索後多出該檔的 50 項測試。',
13:'測試使用獨立資料及暫存目錄。報名活動時的個人行程衝突、刪除學生後的參加者關聯等已知問題，仍列入下一輪追蹤。',
15:'本輪個人提交（Git 紀錄）\n'+subprocess.check_output(['git','show','-s','--format=%h　%as　%an　%s','849d9ce'],encoding='utf8').strip()+'\n\n主要變更：main.py 新增活動與課程篩選入口；modules/course_filter.py 增加節次鐘點參數；tests/test_f4_f5_cli.py 新增 24 個案例。README、介面文件與整合紀錄亦在同一筆提交更新。\n\n前一版 b4efafc 已含組員的 F4、F5 核心與測試。本次個人工作從這個版本開始串接，原始模組保留組員的開發歸屬。',
17:'選擇函式 check_course_feasibility',18:'check_course_feasibility(student_id, course_id, data, constraints, period_times=None)',
19:'這是選單 6 的單門課程檢查。組員原先已實作偏好與 F2 的整合，我在本輪加入 period_times 並將它轉交 F2。這讓 F2 能以同一套鐘點，比對一門課的週節次與活動的起訖時間。',
22:'先驗證 constraints 的格式。發現錯誤即回傳原因，使用者可據此修正輸入。',
23:'呼叫 check_enrollment，傳入學生、課程、共用資料及節次鐘點，沿用 F2 的名額、學分與時段檢查。',
24:'複製 F2 傳回的錯誤清單，再從課程資料找出目標課程；找不到時補上原因。',
25:'逐一比對該課的 time_slots 與學生指定的 unavailable_slots。只要其中一節被禁止，就將該節加入錯誤清單。',
26:'完成所有可執行的檢查後，依原因清單是否為空設定 ok，並保留 F2 回傳的檢查資料。',
27:'例如學生禁排星期一第 1 節，而課程也在該節上課，即使尚有名額，函式仍回傳不可行。整個過程不改動選課紀錄。',
30:'單門檢查目前沿用學生資料內的學分上限。若呼叫端另在 constraints 設定較低的 max_credits，此限制仍待核心函式補上；選單另提供指定清單的學分上下限檢查。',
32:'整合前以 b4efafc 為基準，在 AI 協助下檢視組員的 activities.py 與 course_filter.py，核對新增入口和既有 F2／F3 的依賴。下表分列本輪已處理的項目和仍待討論的規則。非原開發組員對本次整合的正式審查紀錄仍待補入。',
35:'test_activity_add_register_restart_and_timetable：從新增活動、報名到重啟，確認課表仍可讀到該活動。',
36:'test_activity_save_failure_preserves_disk_and_session：模擬活動存檔失敗，核對磁碟與當次使用中的資料都保留原值。',
37:'test_f5_feasibility_uses_activity_clocks_without_enrolling：已有活動時，用提供的鐘點完成單門檢查，並驗證檢查不會新增選課。',
38:'以上案例都位於 tests/test_f4_f5_cli.py。後續修正參加者衝突時，應另外建立「學生在其他教室上課，同時報名活動」的案例，和目前已能判斷的教室占用問題分開驗證。',
40:'協作一　檢查 Iteration 3 的整合缺口',
41:'Prompt：「目前進度到了iteration3 請幫我們看一下程式碼實作上有沒有甚麼問題」',
42:'AI 指出 F4、F5 已有核心函式，使用者仍無法從主選單進入；另發現活動報名及刪除學生的關聯風險。這使我能把可先處理的操作入口與需要團隊決議的資料規則分開。',
43:'判斷與驗證：將修改集中在選單、時間參數與存檔流程，保留既有核心函式；用獨立測資從選單走到存檔、重啟及課表，檢查使用者能否完成整個操作。',
44:'協作二　限定修改範圍與個人反思',
45:'Prompt：「先請你幫我將f4 f5整合進main」。我指定先串接 F4、F5，採用 AI 建議的節次時間轉傳，沿用原本的存檔介面。活動報名衝突等缺陷則留在文件中追蹤。',
46:'這次整合最值得注意的是「檢查通過」之後會發生什麼。學生只是查看可行性時，選課紀錄就應保持原樣；管理員新增活動後，則要能在重啟時找到同一筆資料。這兩種預期結果決定了測試要檢查什麼。',
47:'下一輪我會先和組員確認：刪除已報名的學生時，要擋下刪除，還是同步清理參加者清單。規則確定後，再用重啟案例驗證，並交由非原開發者複查。'}
for i,s in texts.items():replace(ps[i],s)
fill(d.tables[0],[['遭遇問題','解決方式與目前狀態'],['F4／F5 函式已存在，主選單沒有入口。','新增兩組子選單，沿用組員既有的函式介面。'],['建立第一筆活動時，系統內還沒有活動可觸發鐘點輸入。','新增活動與場地查詢明確要求提供十二節鐘點。'],['F5 單門檢查原先無法把節次鐘點帶入 F2。','增加 period_times 選用參數。沒有活動時仍支援既有呼叫方式。'],['活動寫檔失敗可能讓使用中的畫面與磁碟不同步。','沿用先寫檔、成功後才更新當次資料的流程，並加入失敗案例。']])
fill(d.tables[1],[['參數','說明'],['student_id／course_id','學生與欲檢查的課程代號。'],['data','含學生、課程、教室、活動與選課紀錄的共用資料。'],['constraints','學生的偏好與限制，例如不可上課時段。'],['period_times','選用的十二節實際鐘點；已有排定活動時提供給 F2。']])
fill(d.tables[2],[['欄位','說明'],['ok','此門課是否通過已實作的限制檢查。'],['errors','未通過的原因清單，例如衝堂或禁排時段。'],['data','正常完成檢查時帶回 F2 的資料；提前結束時可能沒有此欄。']])
fill(d.tables[3],[['情況','預期行為'],['沒有排定活動，沿用四參數呼叫','沿用既有單門檢查。'],['有活動且提供節次鐘點','核對與活動的時段重疊。'],['課程與活動占用同一教室且重疊','回報教室衝突。'],['課程碰上禁排時段','回報相對應的星期與節次。'],['找不到學生或課程','回傳錯誤，不新增選課紀錄。'],['可行性檢查全部通過','ok 為 True；需要實際加選時由選單 3 辦理。']])
fill(d.tables[4],[['問題','可能影響','改善建議與處理結果'],['F5 未轉傳鐘點。','已有活動時無法正確執行完整檢查。','已修正並驗證活動情境及舊呼叫。'],['F4 報名未完整檢查參加者行程。','學生可能同時參加活動與課程。','待修。應檢查學生課程及其他活動。'],['刪除已報名學生留下無效參照。','重新啟動時可能載入失敗。','刪除政策待決議，再測重啟與寫入失敗。'],['單門檢查未採用自訂學分上限。','指定較低上限時可能錯誤通過。','待修。應同時核對學生原有與自訂限制。'],['儲存測試名稱不符標準探索。','例行測試會漏跑 50 項。','本次以擴大探索複驗，命名待整理。']])
out=Path('output/reports/Iteration3個人報告及工作紀錄.docx');out.parent.mkdir(exist_ok=True)
d.core_properties.title='Iteration 3 個人報告及工作紀錄';d.core_properties.author='陳書涵';d.save(out)
print(len(Document(out).tables),out.stat().st_size)
