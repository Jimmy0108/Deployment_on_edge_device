# GitHub README 編排準則

本文件記錄本專案整理 GitHub 首頁 README 時採用的原則和檢查表。目的在於讓初次造訪者快速理解系統、判斷能否部署，並找到正確的下一步；不是要求所有專案都照同一種模板撰寫。

## 參考依據

### GitHub 官方說明

GitHub 將 README 定位為 repo 訪客通常最先看到的專案說明。官方建議內容回答：專案做什麼、為什麼有用、如何開始、去哪裡求助，以及由誰維護；README 也可連到更完整的文件。[About the repository README file](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) · [Quickstart for repositories](https://docs.github.com/en/repositories/creating-and-managing-repositories/quickstart-for-repositories)

GitHub 會按 Markdown 標題產生導覽目錄；因此標題應可預期、易於掃讀，首頁不用複製整本操作手冊。[About READMEs：自動目錄](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes#auto-generated-table-of-contents-for-markdown-files)

### 社群討論中反覆出現的建議

GitHub Community 的 README 討論常見建議包括：一句話介紹、截圖或 Demo、最短 Quick Start、清楚分節、把複雜設定連到較完整的文件。[What makes a README truly excellent?](https://github.com/orgs/community/discussions/176605) · [Where do I put my project’s README and what should it contain?](https://github.com/orgs/community/discussions/177551)

這些是社群經驗而非官方強制規範。不同專案讀者和用途不同，README 長度、徽章、Emoji、目錄或貢獻章節應依實際需要決定；不可為了套模板而加入沒有維護價值的內容。

## 本專案採用的編排原則

1. **先說清楚用途與現況。** 開頭簡短描述 T35 座艙和 Orin NX 規劃端各自的角色，醒目說明導航是在瀏覽器模擬，不宣稱實車驗收。
2. **先讓人看到成果。** 保留具代表性的座艙或路線畫面，避免讀者先讀大段背景才知道系統長什麼樣。
3. **快速分流部署情境。** 區分 T35 單機模擬、T35＋NX 文字規劃、語音輸入，讓讀者知道每種模式需要哪台設備和哪些外部依賴。
4. **提供可複製的最短起步方式。** 首頁放可用 Release 安裝並啟動的最小步驟；跨機、語音、TLS 等多步驟設定連往專用手冊。
5. **揭露重要限制。** 對於不隨 Release 發布的模型權重、推論執行檔和其他必要項目，明確標成外部依賴，不能讓讀者安裝到一半才發現。
6. **依讀者問題排序。** 「這是什麼 → 能做什麼 → 先準備什麼 → 怎麼開始 → 如何驗收 → 深入文件與分支」。
7. **保留證據，不堆砌文字。** 操作截圖、量測數據、架構細節可以保留；只把摘要放首頁，完整紀錄連到文件。圖要有替代文字、標註實際或模擬來源。
8. **每個承諾可追溯。** 安裝指令對應目前 Release；數據附測量範圍和樣本數；未測試、未公開或尚未完成的事項明確標示。
9. **不虛構專案政策。** 未確認的 License、支援矩陣、相容性或貢獻流程，不自行替作者宣告。

## README 自查表

- [ ] 首屏能看懂專案用途與 T35／NX 分工。
- [ ] 首屏顯示目前可用範圍及模擬／實機界線。
- [ ] 讀者能選單機或雙機部署，並看見模型等外部依賴。
- [ ] 至少一條 Release 安裝與啟動路徑可複製；跨機設定有明確連結。
- [ ] 操作示意圖可載入、有替代文字，且沒有把測試替身說成實際語音或實車結果。
- [ ] 效能數據列出計時範圍、樣本數與快取條件，或連到原始數據。
- [ ] 分支和 Release 用途清楚，預留分支不會被誤認為已完成設備支援。
- [ ] 進階文件有主題式連結，首頁沒有重複整份手冊。
- [ ] 重要相對連結、Release 連結、指令和版本號彼此一致。
- [ ] License 等未確認資訊沒有被猜測或隱藏。

## 套用範圍

此準則用於 repo 根目錄的 `README.md`，作為 GitHub 首頁及新讀者入口。設備專屬 README 可補充該分支的建置細節；`docs/` 保留完整部署步驟、架構、資安、驗收與研究紀錄。後續改動應更新相應文件，而不是把所有內容重新塞回首頁。
