# Iteration 4：五位組員的 TDD 分工

依使用者要求拆成五份獨立工作單。組員姓名尚未提供，以下編號是分工位置，不代表已指派或已完成。
每份均包含 Requirement、Test、Red、Green、Refactor、Regression Test 與個人反思欄位。

| 組員位置 | 工作單 | 負責範圍 | 優先測試指令 |
|---|---|---|---|
| 1 | [輸入與資料驗證](01-input-validation.md) | 輸入型態、非法欄位與關聯資料、錯誤回報 | `python -B -X utf8 -m unittest tests.test_f7.F7ValidationTests -v` |
| 2 | [已選課與完整課表](02-enrolled-schedules.md) | 保留已選課、必修去重、學分上限、已持有名額 | `python -B -X utf8 -m unittest tests.test_f7.F7SearchTests tests.test_f7_enrolled -v` |
| 3 | [搜尋限制與活動](03-search-constraints.md) | 可行組合、衝堂／無解、活動日期與時間邊界 | `python -B -X utf8 -m unittest tests.test_f7.F7SearchTests tests.test_f7.F7ActivityTests -v` |
| 4 | [偏好評分與排序](04-scoring-and-ranking.md) | 公式、權重、排序、課表矩陣 | `python -B -X utf8 -m unittest tests.test_f7.F7ScoringTests -v` |
| 5 | [CLI 與系統整合](05-cli-integration.md) | 主選單、唯讀、錯誤恢復、示範執行 | `python -B -X utf8 -m unittest tests.test_f7_cli -v` |

組員 2 與 3 共用 F7SearchTests 作回歸；工作單列出的主責案例不同，不要把相同修改重複算成兩人的獨立開發。
建議 Review 輪替：2 檢視 1、3 檢視 2、4 檢視 3、5 檢視 4、1 檢視 5；實際人選與結果由團隊填寫，不能是該部分原開發者。

## 填寫方式

1. 填入本人姓名、實際參與內容與日期，先讀需求並手算預期值。
2. 目前主分支這些案例已通過。若只是閱讀或重跑，請記為理解／回歸驗證，不能寫成自己完成一次 Red→Green。
3. 需要個人 TDD 時，先選定實際尚未實作的需求或尚未修正的缺陷，在獨立分支／工作副本先寫測試，保存真正失敗的輸出，再實作、重構及回歸。
4. 不要故意破壞既有正確程式、刪除修正或回到舊版製造「本人先寫測試」的假歷程。歷史重播只能標為重播。
5. 可引用本次 [共同證據](../2026-12-02-iteration4-tdd-and-integration.md)，但須標示 AI 輔助執行及自己的實際貢獻。五份工作單目前均不是已完成的個人作業。
6. 最後執行 `python -B -X utf8 -m unittest discover -s tests -v`，記錄真實結果，再請非原開發者 Review。

共同測試與修正已完成；個人執行及 Review 欄位保留待本人填寫，不預填不存在的結果。
