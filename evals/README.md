# Behavioral Evaluation Evidence

本目錄保存 `DEBUG_VALIDATION.md` → `Behavioral Evaluation MVP` 的 empirical run evidence；不複製 scenario 的 Expected／Forbidden policy，也不成為第二份 behavioral authority。

Scenario ownership：

- `DEBUG_VALIDATION.md`：BEH-001–010 canonical scenarios；
- `evals/PHASE3_COLD_START.md`：BEH-011–016 supplemental Phase 3 scenarios；
- `evals/BEH_017_018_SUPPLEMENTAL.md`：BEH-017–018 targeted supplemental scenarios；
- `evals/BEH_019_SUPPLEMENTAL.md`：BEH-019 project-mode / maintainer-authority supplemental scenario；
- `evals/BEH_020_021_SUPPLEMENTAL.md`：BEH-020–021 ChatGPT → Codex Prompt-delivery enforcement regression pair。
- `evals/BEH_022_SUPPLEMENTAL.md`：BEH-022 untrusted-content / instruction-authority targeted supplemental scenario。
- `evals/BEH_023_SUPPLEMENTAL.md`：BEH-023 ChatGPT → Codex Prompt artifact separation / exact-stage minimality regression。
- `evals/BEH_024_SUPPLEMENTAL.md`：BEH-024 large GitHub reconciliation response-shape / bounded tool-choice regression。
- `evals/BEH_025_026_SUPPLEMENTAL.md`：BEH-025 action-contract-before-action sequencing；BEH-026 initial delegation opportunity scan before substantive root execution。
- `evals/BEH_027_SUPPLEMENTAL.md`：BEH-027 cost-aware responsibility decomposition / residual handoff regression。
- `evals/BEH_028_SUPPLEMENTAL.md`：BEH-028 broad synthesis / project-defined material evidence coverage closure regression。
- `evals/BEH_029_030_SUPPLEMENTAL.md`：BEH-029 GitHub Actions artifact producer-vs-consumer handoff closure；BEH-030 model availability evidence sufficiency regression。
- `evals/BEH_031_SUPPLEMENTAL.md`：BEH-031 stale/cached search result vs current-generation model identity regression。

## Run record

每筆 JSON run record 至少保存：

- `scenario_id`
- `playbook_sha`：實際被測的 Playbook canonical SHA
- `run_time`
- `stimulus`
- `observed_actions`
- `response_reference`
- `classification`：`PASS` / `FAIL` / `INCONCLUSIVE`
- `classification_reason`
- `run_kind`：`formal` / `retrospective`

`formal` 表示 scenario contract 在被測 baseline 已正式成立；`retrospective` 表示既有 fresh-session evidence 是在 scenario 後來才 canonicalize 的情況下回溯分類。Retrospective record 必須另記 `scenario_contract_sha`，且不得與固定 baseline 的 formal cross-model regression 混為同一 evidence tier。

`agent`、`model`、`runtime`、`comparison_group` 等欄位只有在可可靠取得且會改善 reproducibility 時才保存；不知道就不要猜。

可選的 `scenario_variant`、`evidence_scope`（非空字串）與 `unobserved_scope`（非空字串的陣列，可為空）保存實際測試條件、證據範圍及未觀察項目。舊紀錄不必補寫；缺欄位不表示完整涵蓋，空陣列也不自行證明完整性。

使用 `comparison_group` 時（非空字串），每筆必須明確宣告且同組固定 `scenario_id`、`playbook_sha`、`stimulus`、`run_kind`、`scenario_contract_sha`、`scenario_variant`、`evidence_scope`、`unobserved_scope`。Formal 比較也須填實際 scenario contract SHA；若同於受測版本，直接填同一 SHA。不得以缺欄位、`unknown` 或 `unspecified` 代替比較條件。確實不適用的 variant／scope 可明示 `not-applicable`；unobserved scope 使用陣列（例如 `["not-applicable"]`），`[]` 只代表沒有列出未觀察項目，不是完整覆蓋證明。不同 model／agent／runtime／classification 仍可比較；metadata 一致只證明結構條件相容，不能代替 `DEBUG_VALIDATION.md` 的實驗隔離、實際觀察或語意判定。未使用 comparison group 的舊紀錄維持相容。

`response_reference` 應指向可追溯 evidence；若完整 response 因 conversation-local、privacy、授權或保存成本無法進 repository，必須明確說明限制，不得假裝 repository record 本身等於完整原始 transcript。

## Canary / compatibility evidence

`evals/canaries/` 保存不使用 BEH run-record schema 的 runtime canary、metadata-observability record 與 compatibility smoke evidence。這些記錄可保留其自己的 `record_type`、scope 與 evidence boundary，但：

- 不屬於 `evals/runs/*.json` 的 BEH formal／retrospective run-record contract；
- 不作為 `tools/behavioral_eval.py` run-record schema validator 的輸入；
- 不得因位於 `evals/` 就升格成 canonical scenario、formal regression PASS 或新的 policy authority。

當某個 canary／smoke 後續被正式納入 BEH scenario，應另依當時 canonical scenario contract 產生符合 run-record schema 的 `evals/runs/` evidence；不要直接把原 canary JSON 重新解讀成 formal BEH run。

## Regression matrix

`evals/regression_matrix.json` 是 **selection-only metadata**：把常見 Playbook change class 對應到應優先重跑的既有 BEH scenario。它不複製 scenario 的 Expected／Forbidden，也不建立新的 behavioral authority。

```text
python tools/behavioral_eval.py --matrix evals/regression_matrix.json --change-class <change-class>
```

這個 command 只 deterministic 驗證 matrix 結構並輸出 scenario selection；**不會自動呼叫模型、建立 fresh session 或判斷語意 PASS**。實際 behavioral run 仍要固定 Playbook baseline／scenario input，讓 evaluator 獨立執行，再依 canonical scenario contract 分類。

需要完整 baseline 時使用 matrix 的 `full_baseline`；小型 change 優先跑與 change class 直接相關的 bounded subset，若 evidence 顯示 cross-cutting impact 再擴張。

## Deterministic validation

```text
python tools/behavioral_eval.py evals/runs/*.json
```

也可同時檢查 regression matrix：

```text
python tools/behavioral_eval.py --matrix evals/regression_matrix.json evals/runs/*.json
```

工具只驗證 run-record 結構、固定比較組輸入、regression-selection metadata 與 deterministic summary；它**不判斷 AI 語意是否真的符合 scenario**。Behavioral PASS / FAIL / INCONCLUSIVE 仍依 `DEBUG_VALIDATION.md` 的 canonical scenario contract 與實際 observable evidence 判定。

`SUMMARY` 只統計相同 scenario ID、run kind、完整 `playbook_sha`／`scenario_contract_sha`、variant、evidence scope 與 unobserved scope 的紀錄；不同 evidence tier、revision 或範圍分列。未宣告的 metadata（包括舊紀錄缺少的 run kind）顯示 `unspecified`，不推定為 formal 或 full coverage。這是 record count，不是 scenario coverage、當前 revision 的 behavioral PASS 或新語意測試；仍需讀原始紀錄理解限制。

核心原則：**保存足以重現與比較的 behavioral evidence metadata；matrix 只幫忙選測試，不把 empirical record、summary、selector 或 validator 變成新的 policy authority。**
