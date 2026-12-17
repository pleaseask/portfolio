# 林煌耆｜遊戲企劃作品與經歷

公開網址：https://pleaseask.github.io/portfolio/ （GitHub Pages，`main` 分支根目錄；設成不給搜尋引擎收錄）

## 檔案

| 檔案 | 用途 |
|---|---|
| `index.html` | 整個網站，單一檔案。**由 `_build/gen.py` 產生，不要直接改。** |
| `img/` | 網站用的圖（webp）。 |
| `_build/gen.py` | 網站內容的正本：作品、公司、工作內容、名詞說明、側欄亮點都在這裡。 |
| `_build/site.css`、`_build/site.js` | 樣式與互動（側欄、一次一頁、右側蓋板、列印版面）。 |
| `_build/build_pdf.py`、`_build/mkpdf.ps1` | 把網站轉成 104 附件用的 PDF。 |

## 改內容

1. 改 `_build/gen.py`（文字、作品、圖）或 `_build/site.css`（版面）。
2. 重新產生網頁：

   ```powershell
   py -3 _build\gen.py _build .
   ```

3. 本機看：`py -3 -m http.server 8791 --bind 127.0.0.1`，開 http://localhost:8791/ 。電腦寬（1440）與手機寬（375）都看一次。
4. 提交、推上 `main`，一兩分鐘後公開網址更新。

## 轉 PDF（104 附件）

```powershell
powershell -ExecutionPolicy Bypass -File _build\mkpdf.ps1
```

產出 `_build\林煌耆_遊戲企劃作品集.pdf`（不進版本控制）。需要 Python 的 pillow、pymupdf、fonttools，以及 Edge。

## 內容守則

- 每一頁不超過兩個畫面高；細節收進右側蓋板，或拆成側欄的另一頁。
- 側欄在電腦上預設不用捲：公司底下的作品預設收合。
- 時間不寫死（只留履歷上真的有、能加分的）；不用否定式開頭；能用流程圖就不用大段文字。
- 不放電話、信箱、地址；不放公司營運數字、程式原始碼、帳號密碼。公司畫面的模糊規則見共通守則第十節第 1 點。
