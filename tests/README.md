# 自動化測試計畫

2026-10-30 完整回歸：110 個測試通過，涵蓋 F1、儲存、F2、F3 與 CLI 整合。
2026-11-13 F4／F5 CLI 整合：新增 24 項測試，標準探索共 235 項通過；
使用 `python -B -X utf8 -m unittest discover -s tests -p '*test*.py' -q` 納入 storage_test.py 後，共 285 項通過。
storage_test.py 未以 test_ 開頭，因此不會被下方標準命令探索；這是既有測試命名待修項目。
執行結果為 0 個測試時，不代表功能通過。

使用 Python 標準函式庫 unittest：

```powershell
python -m unittest discover -s tests -v
```

新增檔案以 test_ 開頭，例如 test_management.py。測試直接呼叫核心函式，不依賴 input()。
存取測試使用 tempfile.TemporaryDirectory，不覆寫 data/ 內的專案資料。

## F1～F6 驗收目標

至少 30 個案例：正常、邊界、錯誤及衝突各至少 10 個。

以下為現有測試中可明確分類的 35 個案例子集，其他測試亦納入完整回歸：

| 類型 | 案例數 | 可追溯位置 |
|---|---|---|
| 正常 | 11 | test_f2.py 的 Normal cases 區段 4 個，加 test_timetable.py 的 normal cases 區段 7 個 |
| 邊界 | 10 | test_f2.py 的 Boundary cases 區段：學分剛好上限、最後名額、星期日 c、相鄰節次、活動恰好結束、取消活動、不同星期、零學分、多時段只計一次、無其他學生 |
| 錯誤／衝突 | 14 | test_f2.py 的 Error and conflict cases 區段：同時多限制、全部課程／教室衝突、活動衝突、重複選課、無效代號與格式等 |

整合測試見 test_f2_f3_integration.py；活動週別、時間邊界與空堂測試見 test_activity_timetable.py。
F4／F5 的選單、活動存檔／重啟／課表、失敗回復、教室篩選及唯讀課程檢查，見 test_f4_f5_cli.py。
測試中提供的節次時間是合成測資，不代表學校實際時間。

| 類型 | 優先案例 |
|---|---|
| 正常 | 新增學生與課程、查詢、存檔後讀回、產生課表 |
| 邊界 | 學分剛好達上限、最後一個名額、星期 7、節次 c、相鄰時間區間 |
| 錯誤及衝突 | 重複代號、無效學分、非法節次、課程額滿、多個衝突同時存在、損壞資料 |

至少準備 20 門課程、15 名學生、5 間教室；F4 至少 10 項活動。
目前 data/ 有 20 門課程、15 名學生與 5 間教室，活動／選課清單為空；測試自行建立獨立測資。
F4 已有 test_f4_simulation.py 的 10 項活動模擬；完整 F1～F6 驗收及組員 Review 仍待完成，不能只以測試數量判定全部功能完成。
第 10 週起新增核心功能須先寫失敗測試，保存 TDD 過程。

## Iteration 4：F7 驗證

2026-12-02 本次驗證：新增 43 項測試，連同原有 test_f7_enrolled.py 的 1 項，共 44 項 F7 測試通過。
標準探索共 279 項通過；使用 `-p '*test*.py'` 納入 storage_test.py 後，共 329 項通過。

```powershell
python -B -X utf8 -m unittest tests.test_f7 tests.test_f7_enrolled tests.test_f7_cli -v
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 -m unittest discover -s tests -p '*test*.py' -q
```

| 測試類別 | 方法數 | 涵蓋內容 |
|---|---|---|
| F7ValidationTests | 9 | 錯誤容器、非法課程／時段、選課關聯、學生學分、未知代號、矛盾限制、權重及直接函式錯誤 |
| F7SearchTests | 14 | 完整課表、已選學分、有效上限、已選額滿必修、固定課衝突、無解、必修、名額、重複代號、空清單、結果上限、輸入不變與獨立枚舉比對 |
| F7ActivityTests | 6 | 部分重疊、指定週、相鄰時間、取消／未參加、非法日期／缺少時間、固定課與活動衝突 |
| F7ScoringTests | 5 | 公式精確值、權重改變排序、零／極大權重、星期日 c 節、拒絕覆寫衝堂 |
| TestF7EnrolledCourses | 1 | 原有已選課衝堂回歸 |
| F7CliTests | 9 | 主選單、完整課表、重啟後結果、無解、錯誤恢復、唯讀檔案比較、活動時間與獨立示範入口 |

正常案例包含完整課表與加權推薦；邊界案例包含學分恰等上限、已選最後名額、0 筆候選、limit=0、星期日 c、相鄰活動；錯誤案例包含超額、衝堂、矛盾限制及非法資料。
測資在記憶體或暫存資料夾建立；示範入口測試唯讀載入正式資料。
完整過程與實際輸出見 [TDD 與整合紀錄](../docs/records/2026-12-02-iteration4-tdd-and-integration.md)。
