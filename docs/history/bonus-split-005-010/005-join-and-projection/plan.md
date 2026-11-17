# Implementation Plan: 005-join-and-projection（BF-03、BF-04）

**Branch**: `work/claude-bonus-20261117` | **Date**: 2026-11-17 | **Spec**: [spec.md](spec.md)

## Summary

新增教師專用「加入連結」與「投影快照」兩個唯讀 API，學生頁讀網址活動碼預填，教師頁產生 QR（只在有非 localhost 位址時），以及沒有管理操作的獨立投影頁。區網模式由 `run_local.py --lan` 明確選用。

## Technical Context

- **後端**：Python 3.11、FastAPI、SQLAlchemy、PostgreSQL 18（沿用）。新增設定 `join_base_url`（`QUIZFLOW_JOIN_BASE_URL`），`run_local.py --lan` 自動填入偵測到的私有 IPv4，並把 `http://<ip>:<port>` 加入允許來源。
- **前端**：React＋Vite（沿用）。新增 npm 套件 `qrcode@1.5.4`（瀏覽器內產生 QR，不連外部服務）與 `@types/qrcode@1.5.5`。新頁 `/teacher/projector?activity=<id>` 由 `main.tsx` 依路徑選擇。
- **測試**：pytest 整合測試（真 PostgreSQL cluster）、vitest＋Testing Library。
- **限制**：不改既有 API 回應欄位；不改 `common/`。

## Constitution Check

| 原則 | 檢查 | 結果 |
|---|---|---|
| II 有效提交唯一權威 | 只新增唯讀 API，不碰提交與順位 | PASS |
| III 最小暴露 | 投影資料是白名單欄位；測試斷言沒有密碼、答案、順位、勝出欄位；學生 API 不變 | PASS |
| V 測試先行 | 先寫失敗測試（API 欄位、QR 條件、預填） | PASS |
| VI 簡單架構 | 投影資料由 ProjectionService 新函式產生，不新增服務 | PASS |
| VII Diagram First | component.puml 新增 ProjectorUI 與 join link，重新轉 PNG（見下） | 改圖，依使用者 2026-11-17 指示先略過人工看圖、隔天補看 |

## Diagram 影響

- `component.puml`：新增 `ProjectorUI`；`TeacherUI`／`ProjectorUI` → `ProjectionService` 的投影快照（redacted）；`StudentUI` 讀 join link 的活動碼。
- class／sequence：不變（無新資料表、無新交易）。

## 設計

### API（寫入 [api-contract.md](../../../../specs/_shared/contracts/api-contract.md)「加分功能」段）

- `GET /api/teacher/activities/{id}/join-link` → `{ "path": "/?code=ABC234", "url": "http://192.168.1.5:8000/?code=ABC234" | null, "lan": bool }`。
  - `url` 的基底：`settings.join_base_url`；沒有時，若教師請求的 Host 不是 loopback（`localhost`、127.0.0.0/8、::1），用請求的 scheme＋host；否則 `null`。
- `GET /api/teacher/activities/{id}/projection` → `{ state, activityCode, joinUrl, groups:[{name, joined}], questions:[{displayNumber, sheetName?, submittedGroups}], groupCount, awaitingPublication }`。在同一個 REPEATABLE READ 快照內讀取；欄位為白名單。

### 區網偵測（`backend/app/services/netinfo.py`）

- `lan_addresses()`：`socket.getaddrinfo(socket.gethostname(), None, AF_INET)`，保留 `ipaddress.ip_address(x).is_private` 且非 loopback、非 link-local；不連任何外部位址。
- `is_loopback_host(host)`：判斷請求 Host。

### 前端

- `JoinLink` 元件：顯示可複製連結；`url` 存在時以 `qrcode.toDataURL` 產生 QR 圖。
- `StudentPage`：`new URLSearchParams(location.search).get("code")` 預填。
- `ProjectorPage`：輪詢 projection API，三種畫面；沒有任何按鈕（只有「重新整理」以外的元素都不可操作）。

## Project Structure

```text
backend/app/services/netinfo.py        新增
backend/app/services/projection.py     新增 projector_view()
backend/app/api/teacher.py             新增兩個 GET
backend/app/config.py                  新增 join_base_url
backend/scripts/run_local.py           新增 --lan
backend/tests/integration/test_join_projection.py   新增
frontend/src/components/JoinLink.tsx  新增
frontend/src/pages/ProjectorPage.tsx   新增
frontend/src/pages/StudentPage.tsx     預填活動碼
frontend/src/pages/TeacherPage.tsx     加入資訊區加 JoinLink 與投影頁連結
frontend/src/main.tsx                  路由
frontend/tests/join-projection.test.tsx 新增
```

## Complexity Tracking

| 新增 | 理由 | 更簡單的替代為何不用 |
|---|---|---|
| npm `qrcode` | QR 編碼需 Reed-Solomon 等完整實作 | 自寫編碼器易錯；外部 QR 服務會把網址送出去 |
