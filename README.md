# Aero 辦公選品

## Windows 啟動

解壓縮後在有 main.py 的資料夾開 PowerShell。

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn main:app --reload --port 8000
```

開啟 http://127.0.0.1:8000 。管理帳號 jack、merry 的課程密碼為 aero123，客戶帳號 guest 的課程密碼為 guest123。公開展示與詢價可直接使用。訪客在原瀏覽器追蹤自己送出的詢價。

## 資料與部署

使用專案專屬的全新 Neon 資料庫。複製 .env.example 為 .env，在本機填入 Neon 的 DATABASE_URL。啟動時會建立資料表並初始化產品。沒有設定時使用記憶體，關閉服務即重設。

1. 將本目錄檔案推送到自己的 GitHub Repo，保留 .gitignore。請勿上傳 .env。
2. 在 Vercel 的 New Project 匯入 Repo。Root Directory 選含 main.py 的根目錄；使用 FastAPI 框架。於 Environment Variables 設定 DATABASE_URL（Neon 的完整連線字串，含 SSL 參數）。
3. Deploy 後開啟正式網址及 /api/health。應回傳 database_mode 為 postgresql。用無痕視窗測試 /inquiry、/admin 的切換、重整及返回。
4. 課堂驗收使用模擬聯絡資料。記下實際 Vercel 正式網址與 GitHub Repo 網址。作業二繳交 Vercel 網址。

## SPA 與修復紀錄

- 原始三份 HTML 的 Header 與導覽各自管理。現在使用單一 index.html、共用登入區，History API 切換展示、詢價、後台。切換保留篩選、暫存清單與尚未送出的聯絡欄位。
- Bug 1（詢價金額）　對照範例後，原前端已有乘法與數字運費，但 API 原先直接採信前端總額。現在前端顯式轉成數字，後端依現行商品價重新計算。P101 兩件為 890 × 2 + 150 = 1,930 元。
- Bug 2（下架商品）　原始兩個前台請求已帶 active_only，但後端仍受理直接送出的下架品。現在 API 預設只列上架商品、舊暫存清單會同步清理，送單時再次確認狀態。管理員仍能重新上架。
- 登入　原範例以 account 傳送帳號，與後端 username 契約不符。修復後以伺服器簽章的 Session 辨識管理員。
- 資料來源　採用範例 1 的原始文案。P201 定價依該文案為 650 元。P403 定價待確認、預設下架。資料庫新增種子時保留既有調價及上下架結果。

