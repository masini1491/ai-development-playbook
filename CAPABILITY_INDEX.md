# AI Capability Discovery Index

> **Purpose**：這是給 AI／agent／automated reviewer 做 whole-repository capability discovery 的**薄索引（thin discovery surface）**，用來降低「能力已存在，但因沒有讀到正確 canonical owner 而被誤判為缺少」的風險。
>
> **Authority boundary**：本檔不是新的 policy／state／validation authority，不複製完整規則，也不證明某 capability 的 runtime maturity。每個 capability 的正式語意仍由下列 canonical owner／tool／test 決定。

## 使用方式

若任務是 capability inventory、competitive comparison、productization gap analysis、architecture maturity review，或準備宣稱「這個 repository 缺少／沒有／尚未實作 X」：

1. 先用本索引找可能的 canonical owner／implementation／test；machine consumer 也可用 `PLAYBOOK_INDEX.json` 做 stable-ID / path discovery。
2. 依 `CHAT_INIT.md` 與 `AI_CONTEXT.md` 的 `Absence Claim Coverage Gate` 做 bounded read／existence check。
3. 在**最終回答前**，把草稿中的 negative／gap claims（例如「缺少 X」、「尚未支援 Y」、「沒有 Z」）逐條重新 reconcile；若找到任何一層 positive evidence，應描述真正 maturity layer，例如「已有 contract/spec，尚無 automated harness」，不要把 implementation gap 誤寫成 capability absence。
4. 若 repository search／connector coverage 不完整，使用 `NOT FOUND IN CHECKED SCOPE`／等價 evidence-bounded wording，不得升格成 whole-repository absence。

`PLAYBOOK_INDEX.json` 與本檔都是 discovery surface；machine manifest 只保存 stable routing metadata，不取代 canonical Markdown owner。

核心原則：**Discovery index 幫你找到能力；canonical owner 決定能力；final negative-claim reconciliation 防止在 synthesis 階段重新漏掉能力。**

## Capability pointers

| Capability | Canonical owner / implementation pointer | Maturity / discovery note |
| --- | --- | --- |
| New-session bootstrap / task routing | `CHAT_INIT.md` | Minimal bootstrap、task router、direct-leaf bypass、cross-owner review trigger。 |
| Project AI mode selection | `PROJECT_MODES.md` | **Canonical two-value profile contract 已存在**：只接受 `ChatGPT-Only` 或 `ChatGPT+Codex`；未宣告代表 unresolved，不是第三種 mode。 |
| Repository read acquisition / recovery | `CHAT_INIT.md` → `Repository Read Acquisition / Recovery Gate` | Connector-first、public canonical fallback、minimum user-supplied section、fail-closed blocked state；read fallback不擴張 authority或write scope。 |
| Research-bootstrap lifecycle / write boundary / handoff | `PROJECT_BOOTSTRAP.md` → `啟用條件（Activation Gate）`、`Research Write Allowlist`、`Exit / Handoff Gate` | Opt-in pre-implementation research lifecycle／temporary write profile；不形成第三種 Project AI mode，也不因 lifecycle 自動擴張 implementation source write authority。 |
| Reuse-first research / post-adoption context closure | `PROJECT_BOOTSTRAP.md` → `Reuse-First Research Gate`、`Post-Adoption Context Closure Gate` | Architecture freeze 前先做 bounded reuse discovery；採用後以 thin local integration contract 降低長期 upstream Context 成本。 |
| Stage-transition actor revalidation | `PROJECT_BOOTSTRAP.md` → `Stage-Transition Actor Revalidation Gate`；behavioral evidence：`DEBUG_VALIDATION.md` → `BEH-010`、`evals/runs/BEH-010-2026-09-07-formal-001.json` | **Contract + formal behavioral evidence 已存在**；先依 selected Project AI mode，再按 current responsibility／mutation／capability／lower-level authority重新判定 actor，不繼承上一 Stage。 |
| Machine-readable routing discovery | `PLAYBOOK_INDEX.json`；drift/path/section check：`tools/playbook_check.py` + tests | **Routing-only JSON manifest 已存在**；只保存 stable capability ID / owner / section / adapter pointer，不保存 current state。 |
| Project-native conditional activation / ordinary-task hot-path admission | `ACTIVATION_ADAPTERS.md` → `Conditional Activation / Adoption ≠ Activation` | **Canonical conditional-activation contract 已存在**：adoption不等於每個 task都 activate shared Playbook；若 current project governance提供 native gate，ordinary task可留在 project-native route。Shared reporting是另有明確宣告的窄化例外。 |
| Thin activation adapters | `ACTIVATION_ADAPTERS.md`；concrete shims：`CLAUDE.md`、`GEMINI.md`、`ANTIGRAVITY.md`、`.github/copilot-instructions.md`；machine discovery：`PLAYBOOK_INDEX.json`；deterministic drift/authority checks：`tools/playbook_check.py` + tests | **Canonical adapter contract + 4 個 concrete project-level host compatibility shims + machine-index pointers + deterministic static regression 已存在**；這些 shims 只做 bootstrap handoff，不建立 Project AI mode、execution admission／parallel authority。Antigravity executor substitution仍需 current project governance明確 mapping；native marketplace installer、startup hook、generated per-tool command pack 與 live cross-runtime behavioral conformance 仍未宣稱存在。 |
| ChatGPT Custom Instructions host adapter / health check | `ACTIVATION_ADAPTERS.md` → `ChatGPT — copy-ready custom instruction`、`ChatGPT Host Instruction Health Check`；distribution：`CHATGPT_CUSTOM_INSTRUCTIONS.txt`；behavioral evidence：`evals/runs/BEH-002-2026-09-08-chatgpt-custom-instructions-v1.1.json` | **Manual copy-ready user-level adapter + bounded fresh-chat diagnosis 已存在**；project adoption／baseline仍由 current project governance 決定，host setting 不建立 project authority。 |
| Codex global host instruction / health check | `ACTIVATION_ADAPTERS.md` → `Codex — copy-ready global host instruction`、`ChatGPT-side Codex Host Instruction Health Check`；distribution：`CODEX_DESKTOP_INSTRUCTIONS.txt` | **Manual copy-ready global host adapter + bounded ChatGPT-side diagnosis 已存在**；host 設定不建立 project adoption、execution admission 或 repository write authority。 |
| External workflow interoperability / compatibility profiles | `INTEROPERABILITY.md` | **Normative interoperability contract + bounded compatibility profiles 已存在**；只定義 Playbook-side authority／loading／evidence mapping，不宣稱 native installer、auto-detection或live cross-runtime conformance。 |
| Repository information architecture / durable project memory | `AI_CONTEXT.md` → `AI Context Surface Model`、`Cross-boundary Revision Continuity`、`AI Readability / Retrieval Cost Change Gate` | Always-on／Hot／Cold／Evidence／Current canonical／Historical、retrieval cost、Context Cohesion、session-local verified reuse／selective invalidation，以及跨 actor／session／execution boundary 的 minimum revision transport + bounded reconciliation；不建立獨立metadata framework。 |
| Routing integrity / discovery closure | `AI_CONTEXT.md` → `Routing Integrity Contract`；本 Playbook dogfood implementation：`tools/playbook_check.py` + tests | **Cross-project routing-integrity semantics 已存在**：structural edge、first-order discovery closure、authority/hot-path integrity、必要時 behavioral routing。Playbook checker只是本 repository 的 deterministic implementation，不是 adopter必須照抄的 universal schema。 |
| Action / synthesis-evidence / required-artifact closure | `AI_CONTEXT.md` → `Action Contract Closure`、`Material Evidence Coverage Closure` | **Canonical cross-domain closure invariants 已存在**：progressive reading可省略 irrelevant owners，但不得在 applicable minimum contract尚未 closure 前跨越action boundary；broad／multi-domain synthesis若有project-defined material evidence set，需先完成每個applicable domain的最低充分coverage disposition；required artifact則依 applicability → presence → placement → authority/evidence source → content boundary完成closure。Domain set與實際evidence semantics仍由project/domain owner擁有。 |
| Cross-actor user-facing reporting / timestamp / pre-send | `REPORTING.md` → `Applicability / Activation Boundary`、`Shared Presentation Contract`、`Reporting Timestamp`、`Shared Reporting Pre-Send Gate` | **Cross-actor／cross-workflow／activation-independent reporting owner 已存在**：substantive user-facing engineering reply共用 result-first、scope fidelity、progress integrity、absolute timestamp與 final-draft pre-send gate；clock/status/validation truth仍由其下游 owners擁有。 |
| Repository-level absence / capability review | `AI_CONTEXT.md` → `Absence Claim Coverage Gate` | 已有 normative coverage contract；不要把 search miss 當 absence proof。 |
| Untrusted content / instruction-data authority separation | `INFORMATION_INTEGRITY.md` → `Instruction / Data Authority Separation Guard`；behavioral scenario：`evals/BEH_022_SUPPLEMENTAL.md` | Retrieved／observed content 即使含 instruction-like text，也不因 wording 自動取得 Task／Stage、tool-call、write、credential、external-service 或 data-egress authority；BEH-022 提供 targeted fresh-session regression。 |
| Evidence lineage / independence | `INFORMATION_INTEGRITY.md` → `Evidence Lineage / Independence Guard` | Source count 不等於 independent evidence count；fork／mirror／shared upstream lineage 不得膨脹 corroboration。 |
| Temporal semantics / clock identity | `INFORMATION_INTEGRITY.md` → `Temporal Semantics / Clock Identity Guard` | Event／observation／callback／publication／generation time分層；timestamp格式相同不代表時間語意相同。 |
| Negative observation / unknown semantics | `INFORMATION_INTEGRITY.md` → `Negative Observation / Unknown Semantics Guard` | `Not observed ≠ absent`；unknown可 operationally fail closed，但不得被轉成 fabricated fact/default。 |
| Scope-qualified status propagation | `INFORMATION_INTEGRITY.md` → `Scope-Qualified Status / Propagation Guard` | PASS／FAIL／MISMATCH／FROZEN 等只對其 semantic scope 成立；跨 dimension propagation 需明確 aggregation contract。 |
| Private-to-public generalization / mosaic risk | `INFORMATION_INTEGRITY.md` → `Private-to-Public Generalization / Mosaic Guard` | Private evidence可形成 public abstraction，但不自動成為 public provenance；需檢查跨 artifact reconstruction risk。 |
| Original-vs-retrospective evidence integrity | `INFORMATION_INTEGRITY.md` → `Original vs Retrospective Evidence Guard` | Later evidence可改 current truth，但不可把 hindsight回寫成較早 decision point 當時已知／已判斷。 |
| Session compaction / rehydration | `CHATGPT_WORKFLOW.md` → `Session Compaction / Rehydration Contract`；adapter：`SESSION_HANDOFF_TEMPLATE.md` | **Contract + thin handoff adapter 已存在**；自動判斷 compaction 時機／自動產生 handoff 的 runtime automation 尚未宣稱存在。 |
| Behavioral evaluation | `DEBUG_VALIDATION.md` → `Behavioral Evaluation MVP`；`evals/regression_matrix.json`；`tools/behavioral_eval.py` + tests | **Normative BEH contract、formal evidence、deterministic record validator與 bounded regression selector 已存在**；fresh-session model invocation／semantic grading仍是 external/manual layer。 |
| Deterministic validation / enforcement admission | `DEBUG_VALIDATION.md` → `Deterministic Enforcement Admission Gate`；`tools/playbook_check.py` + tests | Policy與 executable checker分層；checker只證明實際檢查的 invariant。 |
| Adoption Doctor | `AGENTS.md` → `Maintainer tooling execution pointer` → `tools/README.md` → `Adoption Doctor input acquisition`；implementation：`tools/adoption_doctor.py` + `tests/test_adoption_doctor.py` | Read-only/report-only；支援 Local Path Mode 與 ChatGPT GitHub Snapshot Mode；tool-specific execution/input contract已下放到 maintainer tooling leaf。 |
| GitHub connector-first snapshot acquisition | `tools/README.md` → `ChatGPT GitHub Snapshot Mode`；authority pointer：`AGENTS.md` → `Maintainer tooling execution pointer` | Connector retrieval capability 與 local runtime/network capability分層；snapshot是 execution input，不是新 authority。 |
| GitHub operational routing / verified transport / sensitive-data history remediation / Actions / Release | `GITHUB_OPERATIONS.md` → `GitHub Operation Routing`、`Inbound Verified Transport`、`Outbound Repository Mutation`、`Sensitive Data / Secret Exposure Remediation`、`Remote Deterministic Execution`、`Tag / Release Publication` | **GitHub-specific operational owner**：把已授權的 GitHub acquisition／transport／mutation／sensitive-data recovery／remote execution／publication轉成可驗證 recipes；資料分類仍由 project governance／`INFORMATION_INTEGRITY.md` 決定，authority與 validation semantics仍由既有 owners 決定。 |
| Conversation-scoped repository write authority | `REPOSITORY_EXECUTION.md` → `聊天室級 Repository 寫入鎖` | `Repository access ≠ conversation write authority`；同一聊天室只有一個 Current Write Target。 |
| Repository lower-level actor / path-action authority | `REPOSITORY_EXECUTION.md` → `Repository Actor Topology / Maintenance Ownership`；behavioral scenario：`evals/BEH_019_SUPPLEMENTAL.md` | **Normative contract + regression scenario 已存在**；selected Project AI mode決定參與的AI profile，repository governance再縮窄source/docs/tests/tooling等path/action responsibility。Lower-level authority不建立第三種Project AI mode，Playbook也不把ChatGPT→Codex handoff固定成universal workflow。 |
| Permission / capability layering | `REPOSITORY_EXECUTION.md` → `授權與能力分層` | Task authorization、execution permission、credential capability取交集。 |
| Completion evidence / canonical read-back | `DEBUG_VALIDATION.md` → `完成證據關卡` | Agent自然語言 report不是 remote completion authority。 |
| AI-originated durable work admission | `CHATGPT_WORKFLOW.md` → `AI-originated Durable Work Admission Gate` | Observation／recommendation／admitted work分離；Cold candidate不自動取得 execution authority。 |
| Evidence lifecycle / real-world evidence | `DEBUG_VALIDATION.md`；embedded/hardware差異另見 `EMBEDDED_PROJECTS.md` | Software/test evidence不自動覆蓋 hardware／bench／production／user-observed evidence。 |
| Cost-aware execution | `CODEX_EXECUTION.md` | `Evidence → Context → Model → Reasoning → Agent → Validation`，依證據逐層 escalation。 |
| Child delegation / subagent routing | `CODEX_EXECUTION.md` → `Delegation Opportunity Scan`、`Subagent / Delegation Gate`、`Nested Routing / Recursive Orchestration Guard`、`Parallel Multi-Agent Gate`；Prompt-side authorization：`CHATGPT_WORKFLOW.md` → `Child Delegation / Profile-Override Authorization Handoff` | **Delegation contract 已存在**；scan只找 plausible candidate，spawn仍需 bounded gate；Allowed child mutation不超過 Stage-authorized scope ∩ delegated responsibility ∩ path/action authority ∩ execution permission ∩ credential capability，nested／parallel另有獨立 gate。 |
| Child model / reasoning profile override | Prompt authorization：`CHATGPT_WORKFLOW.md` → `Child Delegation / Profile-Override Authorization Handoff`；execution semantics：`CODEX_EXECUTION.md` → `Root Profile Authority / Child Profile Override`、`Child Profile Override 回報（Completion / Final）` | **Delegation authorization ≠ profile-override authorization**；沒有 override authority時child繼承 parent profile；Execution Profile或runtime route若改變 Inference Destination，另受 `REPOSITORY_EXECUTION.md` data-egress boundary約束。Execution Profile ≠ Inference Destination；final report區分 requested/accepted override與 independently observable effective profile。 |
| ChatGPT bounded ephemeral execution | `CHATGPT_RUNTIME_EXECUTION.md` | Runtime capability不等於 repository mutation authority；只執行最低充分 deterministic workload。 |
| Research / architecture / ownership | `RESEARCH_ARCHITECTURE.md` | Research、state/lifecycle、target/capability、ownership與 external-service authority separation。 |

## Maturity wording guard

Capability review 至少區分下列層級；不是每項能力都必須同時擁有全部層級：

`policy / contract → executable implementation → deterministic tests / behavioral evidence → distribution / activation adapter`

因此建議寫：

- `Behavioral Evaluation MVP contract and regression-selection metadata exist; fresh-session invocation / semantic grading remain external.`
- `Session Compaction / Rehydration contract and handoff adapter exist; automatic compaction runtime not evidenced.`
- `Machine-readable routing manifest exists; native per-runtime activation hooks/installers not evidenced.`
- `External workflow interoperability contract exists; native integration and cross-runtime conformance remain separate maturity layers.`

避免寫成：

- `Behavioral evaluation does not exist.`
- `Session compaction is missing.`
- `Routing capability is absent.`
- `External workflow integration is absent.`

除非已完成與 claim scope 相稱的 bounded coverage，且 current canonical evidence確實支持 whole-repository absence。