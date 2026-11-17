# Tasks: 005-join-and-projection（BF-03、BF-04）

**Input**: [spec.md](spec.md)、[plan.md](plan.md)；共同契約 [api-contract.md](../../../../specs/_shared/contracts/api-contract.md)。
**Tests**: 每個子功能先寫失敗測試再實作；完成條件是前後端測試全過。

## Phase 1：Diagram First

- [X] T123 [BF-03] [BF-04]（依賴：F004_P0。）更新 `diagrams/component.puml`：新增 ProjectorUI、join link 與 redacted projection；以 `java -DPLANTUML_LIMIT_SIZE=16384 -jar ..\plantuml.jar "./diagrams/*.puml"` 重新產生 PNG，結果記入 `diagram-render-log.md`。

## Phase 2：User Story 1 — QR／連結加入（BF-03）

- [X] T124 [BF-03]（依賴：T123。）新增 `backend/tests/integration/test_join_projection.py` 的加入連結案例並確認紅燈：預設只有相對路徑、`url` 為 null；設定 `join_base_url` 後 `url` 為完整網址；教師以非 loopback Host 請求時用該 Host；連結不含組別與密碼；不存在的活動 404（本產品只有單一教師身分，沒有「其他教師」）；以連結活動碼加入時錯誤密碼被拒、正確才加入；允許來源含區網來源時 POST 通過。
- [X] T125 [BF-03]（依賴：T124。）實作 `backend/app/services/netinfo.py`、`Settings.join_base_url`、`GET /api/teacher/activities/{id}/join-link`、`run_local.py --lan`（綁 0.0.0.0、偵測私有 IPv4、加入允許來源），使 T124 轉綠。

## Phase 3：User Story 2 — 教師投影頁（BF-04）

- [X] T126 [BF-04]（依賴：T123。）在 `test_join_projection.py` 新增投影案例並確認紅燈：WAITING／ACTIVE／ENDED 三階段的欄位隨階段變化；整份回應不含 password、answers、text、rank、winner、acceptedEventSeq 等鍵或答案文字；學生 cookie 不可讀、不存在的活動 404。
- [X] T127 [BF-04]（依賴：T126。）實作 `projection.projector_view()` 與 `GET /api/teacher/activities/{id}/projection`，使 T126 轉綠。

## Phase 4：前端（BF-03、BF-04）

- [X] T128 [BF-03] [BF-04]（依賴：T125,T127。）新增 `frontend/tests/join-projection.test.tsx` 並確認紅燈：`url` 為 null 時不顯示 QR、只顯示可複製連結與說明；有 `url` 時顯示 QR 圖；學生頁以 `?code=` 預填活動碼且仍需密碼；投影頁三階段畫面、沒有任何按鈕、不顯示密碼。
- [X] T129 [BF-03] [BF-04]（依賴：T128。）實作 `JoinLink.tsx`、`ProjectorPage.tsx`、`StudentPage.tsx` 預填、`TeacherPage.tsx` 加入資訊區與「開啟投影頁」連結、`main.tsx` 路由；安裝 `qrcode@1.5.4` 與 `@types/qrcode@1.5.5`，使 T128 轉綠，前後端全部測試通過。

## Dependencies

T123 → T124 → T125；T123 → T126 → T127；T125＋T127 → T128 → T129。
