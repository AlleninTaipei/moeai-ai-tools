# AI 工具庫瀏覽器

經濟部產業競爭力輔導團 [AI 工具庫](https://eii.nat.gov.tw/moeai-plus/ai-tools) 的非官方瀏覽介面. 可依分類, 供應商, 價位, 來源與計價方式篩選 737 項 AI 工具, 並依金額或月均價排序.

本專案為個人整理, 與經濟部, 產業發展署及工研院無關. 工具資料的著作權屬原網站所有. 廠商聯絡方式請至原工具庫查詢.

## 檔案

| 檔案 | 說明 |
|---|---|
| `index.html` | 網頁本體, 不需建置 |
| `tools.js` | 工具資料, 由 `scripts/update_data.py` 產生 |
| `scripts/update_data.py` | 重新抓取工具庫資料 |
| `docs/AI工具庫上架申請須知-115年3月版.pdf` | 官方上架申請須知, 網頁「上架工具的共同條件」依此整理 |

直接用瀏覽器開啟 `index.html` 即可使用, `tools.js` 必須和它在同一個資料夾.

## 更新資料

```
python scripts/update_data.py
```

程式會讀取原工具庫使用的公開 Google Sheets, 並做以下整理:

- 從價格原文解析金額, 使用月數與計價方式 (訂閱 / 買斷). 有多個方案時取最低金額.
- 合併同一家公司的不同寫法, 例如「中華電信」與「中華電信股份有限公司」.
- 拆開一筆列出多家經銷商的共契品項.
- 不輸出廠商聯絡人與聯絡方式.
- 寫入擷取日期 (`window.TOOLS_DATE`), 顯示在網頁頁尾.

自動解析可能有誤, 網頁卡片展開後會顯示價格原文.

## 部署

網站以 GitHub Pages 發布: https://allenintaipei.github.io/moeai-ai-tools/

部署來源是 `main` 分支的根目錄. 推送到 `main` 後, GitHub 會自動重新建置, 約一分鐘後網站更新, 不需要其他步驟.

### 更新網站

```
python scripts/update_data.py
git add -A
git commit -m "更新工具資料"
git push
```

`update_data.py` 會把執行當天的日期寫入 `tools.js`, 網頁頁尾的擷取日期會自動跟著更新.

只修改網頁或文件時, 略過第一行即可.

### 確認部署結果

到 repo 的 Actions 分頁查看 "pages build and deployment" 是否成功, 或用 GitHub CLI:

```
gh api repos/AlleninTaipei/moeai-ai-tools/pages/builds/latest --jq '.status, .commit'
```

`status` 為 `built`, 且 `commit` 是剛推送的版本, 就表示已上線.

### 從頭部署到其他 repo

1. 建立公開 repo, 將本專案推送到 `main` 分支. 免費帳號的 GitHub Pages 只支援公開 repo.
2. 到 repo 的 Settings > Pages, Source 選 "Deploy from a branch", Branch 選 `main`, 資料夾選 `/ (root)`.
3. 約一分鐘後可在 `https://<帳號>.github.io/<repo 名稱>/` 瀏覽.

### 注意事項

- `.nojekyll` 讓 GitHub Pages 直接提供原始檔, 不經 Jekyll 處理, 請保留.
- `tools.json` 列在 `.gitignore`. 它是早期含廠商聯絡資料的版本, 網頁已不使用, 不要提交.
- 網站是公開的, 任何人都能讀取 `tools.js` 的全部內容. 加入新欄位前, 請確認不含個人資料.
- 上架申請須知若有新版, 將 PDF 放進 `docs/`, 並修改 `index.html` 中的連結, 檔名與頁數.
