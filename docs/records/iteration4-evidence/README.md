# Iteration 4 實際執行證據

本目錄保存 2026-12-02 本次 AI 輔助開發的真實命令輸出，完整對照見
[共同 TDD 與整合紀錄](../2026-12-02-iteration4-tdd-and-integration.md)。
這些輸出不代表五位組員都曾親自執行；個人工作請依 [五份工作單](../iteration4-tdd/README.md) 留下自己的證據。

- baseline：修改前回歸與來源／正式資料 SHA-256。
- red-validation／green-validation：輸入與資料驗證。
- red-search／green-search：完整課表、搜尋與評分修正。
- red-cli：主選單與示範入口尚未實作時的失敗。
- cli-integration-attempt：第一次 CLI 整合仍有 1 項失敗的輸出。
- green-integration：修正後 F7 共 44 項通過；JSON 為當時來源雜湊。
- refactor：快取剩餘學分與共用課表顯示後，共 44 項通過。
- regression／regression-expanded：全套 279／329 項通過。
- demo：修正後獨立示範輸出。
- document-checks.json：15 份 Markdown 的 UTF-8／HTML 結構／連結檢查、測試方法數與正式資料未變更驗證。

檔名 Red／Green 指當次實際階段，不表示原始 F7 的歷史 TDD。未建立不存在的歷史提交或個人成果。
