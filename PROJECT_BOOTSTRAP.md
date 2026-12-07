# Project Research Bootstrap Lifecycle

> **Authority**：pre-implementation project bootstrap 階段的 ChatGPT research / synthesis direct-write boundary、lifecycle activation / exit、以及與 implementation actor selection / handoff 的責任切換。
>
> **Read when**：新 repository／新產品開案仍以 ChatGPT 蒐集 reference、比較方案、形成 requirements / architecture premise 為主，穩定 implementation actor / source mutation lifecycle 尚未接手，且只允許 `/TASKS.md` 會造成不必要的 handoff / bookkeeping 成本。
>
> `research-bootstrap` 是 project lifecycle／temporary write profile，**不是第三種 Project AI mode**。Project AI mode 仍只由 `PROJECT_MODES.md` 的 `ChatGPT-Only | ChatGPT+Codex` 決定；本檔只在 selected mode 之下提供 pre-implementation research direct-write boundary。本檔也不改變一般 implementation repository 的 source write boundary。

## 啟用條件（Activation Gate）

`research-bootstrap` 是 **project 明確 opt-in lifecycle**，不是因 repository 很新、Codex 尚未出現、或 ChatGPT 已能寫 GitHub 就自動成立，也不取代 `Project AI mode` declaration。

至少需要：

1. 使用者明確指定唯一 `Current Write Target Repository`；
2. project 已依 `PROJECT_MODES.md` 明確選定 `ChatGPT-Only` 或 `ChatGPT+Codex`；
3. 使用者明確表示目前處於 pre-implementation research / bootstrap 階段，或明確要求啟用等價 lifecycle；
4. project governance 明確保存 lifecycle state 與 ChatGPT 可寫的 research paths；
5. 若 repository 已存在更高權威 governance，必須與它相容，不得用本 lifecycle 覆蓋既有禁止事項。

推薦 declaration：

```text
Project AI mode: ChatGPT-Only
Research bootstrap lifecycle: active
ChatGPT Research Write Allowlist:
- /TASKS.md
- /research/**
- /docs/architecture/**
```

`Project AI mode` 也可以是 `ChatGPT+Codex`；`research-bootstrap` 只控制 pre-implementation research write boundary，不改寫 mode actor profile。Path 只是示例；project 可選 `references/**`、`docs/research/**`、`PROJECT_BOOTSTRAP.md` 或其他等價 surface。**只有明確列出的 path 可因本 lifecycle 直接寫。**

## Bootstrap Governance Initialization Exception

為避免「新 repo 尚未有任何 durable governance，卻必須先有 maintainer 才能建立 bootstrap allowlist」的循環，本手冊提供一個非常窄的初始化例外：

- repository 尚未存在 project governance，或只有不衝突的空／template governance；
- 使用者當次明確選定 `Project AI mode: ChatGPT-Only | ChatGPT+Codex`，並明確要求 ChatGPT 初始化該 repository 的 `research-bootstrap` lifecycle；
- ChatGPT 只可建立／補入**最低充分 bootstrap governance**：使用者已選定的 Playbook baseline、使用者已選定的 `Project AI mode`、`Research bootstrap lifecycle: active`、明確 Research Write Allowlist、project-specific authority precedence、no self-expansion boundary；
- 這個例外不授權 ChatGPT 建立 source implementation policy、CI policy、deployment policy、security credential policy 或其他與啟動 research lifecycle 無關的治理內容；
- repository 已有 material governance 時，不得用此例外重寫／取代它。需要改變 existing governance 時，回到該 repository 的既有 governance mutation contract。

核心原則：**Bootstrap initializer 解決「誰先建立研究寫入邊界」；它不建立第三種 Project AI mode，也不是一般 governance write permission。**

## Reuse-First Research Gate

在 `research-bootstrap` 階段，**成熟能力的 reuse discovery 必須發生在 architecture freeze 與 implementation actor commitment / handoff 之前**；不能等到 implementation actor 已準備實作某個功能時，才臨時檢查是否已有成熟做法。

推薦流程：

`Requirement discovery → Domain decomposition → Bounded reuse discovery → Candidate evaluation → Reuse / Adapt / Gap map → Architecture freeze → implementation actor admission`

一般原則：

- 先把需求拆成具有獨立工程責任的 capability / domain，例如資料來源、storage/query、scheduler、notification、protocol adapter、UI component、backtest、import/export、device integration；不要只用產品名稱做一個寬泛搜尋。
- 對**成熟領域、material engineering cost、或合理存在 upstream reuse 可能性**的 capability，ChatGPT 主動做 bounded discovery；不等使用者逐項提醒「先找 GitHub」。
- Discovery 優先檢查官方 implementation / SDK / sample、成熟 GitHub repository、library / driver、reference architecture、interoperability / test evidence；詳細研究與 license/provenance 規則仍服從 `RESEARCH_ARCHITECTURE.md` 的 `避免重造輪子關卡`、`漸進式外部研究`、`來源與授權`。
- 找到候選後，不只回答「有沒有」，還要判斷可直接 `REUSE`、需要 `ADAPT`、僅 `REFERENCE-ONLY`、或必須自行補 `GAP`。既有 `Reference Adoption State` 可用時直接沿用，不另造平行狀態系統。
- Architecture freeze 前，對會 materially 影響 implementation scope 的 capability，應形成最低充分 **Reuse / Adapt / Gap Map**；不用追求固定表格格式，但至少能回答：候選來源、採用判斷、可重用 boundary、project-specific gap、implementation actor 不應重造的 layer。
- 若一份高權威候選已足以支持 reuse/adapt decision，就停止擴張；不要求每個 capability 固定搜尋多個 repo。若未發現成熟候選，也要把「已做 bounded discovery、目前 gap 仍存在」與搜尋範圍／限制說清楚，避免後續 implementation 把 search miss 當成世界上不存在 upstream。
- 簡單、低成本、明顯 project-specific 的局部能力，不為形式強制建立 reuse ceremony；本 gate 的目的是真正避免高成本重造，不是把所有 helper 都變成研究專案。

建議 handoff / implementation summary 可採：

```text
Capability: <name>
Candidate: <repo / library / SDK / none after bounded discovery>
Decision: REUSE | ADAPT | GAP | REFERENCE-ONLY
Reusable boundary: <what upstream already solves>
Project-specific gap: <what remains ours>
Implementation invention boundary: <layers implementation actor must not rebuild without new evidence>
```

核心原則：**成熟能力先證明哪些可以 reuse / adapt，再設計我們真正缺的 gap；implementation actor 的工作邊界應由 gap 決定，而不是由空白畫布決定。**

## Stage-Transition Actor Revalidation Gate

在 `research-bootstrap` 或其後續 implementation lifecycle 中，**前一個 Stage 由某 actor 執行，不代表下一個 Stage 也應自動交給同一 actor**。每當 current Stage 完成、task responsibility materially 改變、或下一步從 implementation 轉回 research / evidence / synthesis / fixture closure 時，ChatGPT 應重新做一次最低充分 actor admission，而不是沿用上一輪 actor inertia。

推薦判斷：

`Next work → selected Project AI mode → decompose materially distinct responsibilities / mutation needs → resolve current Stage assignment per responsibility → re-read only the current actor-routing authority if stale or materially changed → choose lowest-sufficient authorized actor per responsibility → direct execution + residual handoff | single-actor execution | STOP`

一般原則：

- 若下一步主要是官方／外部資料 retrieval、bounded research、fixture / corpus 蒐集、provenance、comparison、schema / edge-case synthesis、read-only validation analysis，且 ChatGPT 目前 tool/runtime 與 project authority足以完成，**預設由 ChatGPT 直接處理**；不要只因上一 Stage 用過 Codex 就先產生 Codex Prompt。
- 上述 ChatGPT-direct default只在 current Task／Stage responsibility尚未把該 work明確分派給其他 actor時適用；**read-only access本身不覆蓋 current Stage ownership**。若既有 actor split把本可由ChatGPT低成本完成的大量 research與一個較小、由 coding-agent executor 擁有的 mutation綁在一起，且 ChatGPT有合法 coordination revision authority，先 revision同一 Stage成 responsibility-level split並完成 canonical read-back，再依 [Actor Admission / Handoff Gate](CHATGPT_WORKFLOW.md#actor-admission--handoff-gate) 讓本 Stage 已解析且獲授權的 executor 只接 residual mutation；不得一邊忽略 Stage assignment、一邊以「省流量」為由私下換 actor。
- Stage-transition cost optimization以 end-to-end cost為準：避免讓 scarce coding-agent quota承擔大量可由ChatGPT完成的 retrieval／reasoning，也避免為了形式拆得太細而產生更高 handoff／reconciliation成本。最低成本永遠受 correctness、authority、evidence與validation標準約束。
- 若下一步需要 production/application/firmware source mutation、executable tests、build/dependency/tooling、CI/release/deploy 或其他 implementation artifact，先依 selected `Project AI mode` 決定可參與的 AI profile，再套用 current project governance／Stage 的 lower-level authority：`ChatGPT+Codex` 只有明確分派給 coding-agent responsibility 時才 handoff；`ChatGPT-Only` 不製造 Codex handoff，改由 ChatGPT在實際已授權 scope內處理或因 authority/capability不足而 STOP。
- Actor 判斷以**selected Project AI mode、目前工作的 responsibility、required mutation surface、execution capability 與 project authority**為準，不以「之前是誰做的」或「project已進 implementation phase」單獨決定。
- 長時間 project chat 若 current Playbook / project governance 在 session 開始後可能已演進，而且下一步 actor choice會改變成本或 authority，先 bounded rehydrate **mode／actor-routing relevant sections**；不全文重讀 Playbook，也不把舊 conversation 的 actor分工當永久 current truth。
- 若 current authority未改、task responsibility也沒有 material轉換，不為每個小步驟重跑完整 rehydration；這是 stage-transition gate，不是 per-message ceremony。
- ChatGPT 能直接做某個 research/evidence工作，不代表取得 source implementation write authority；反之，在 `ChatGPT+Codex` 中某 coding agent 是 authorized implementation maintainer，也不代表所有 non-implementation工作都必須透過該 agent。

核心原則：**Actor choice is stage-local inside the selected Project AI mode, not inherited. Re-evaluate at responsibility transitions; use the lowest-sufficient authorized actor.**

## Post-Adoption Context Closure Gate

Reuse / Adapt 能降低初次 implementation cost，但若後續每個 Task 都重新讀大量 upstream source、examples、tests 與 internal architecture，節省的成本會被長期 Context 消耗追回來。因此，material upstream integration 在完成 gap implementation 與最低充分 validation 後，應建立**薄型 local integration contract**，把成熟 upstream internals 從 ordinary default Context 降為 condition-triggered detail。

推薦 lifecycle：

`Reuse discovery → adopt / adapt → implement project gap → validate integration → freeze thin local integration contract → ordinary work reads contract + project-owned code → expand upstream internals only on trigger`

Thin contract 不要求建立固定檔名或額外 ceremony；可放在 project 已存在的 architecture / integration / reference owner。只需保存後續 task 真正需要的最低充分資訊，例如：

- upstream identity / pinned version、revision 或 dependency range；
- upstream 擁有並已解決的 responsibility / layer；
- project 自己擁有的 adapter、policy、extension、gap；
- stable integration points / public API / contract；
- project-specific assumptions、known limitation、license / provenance pointer；
- **Implementation invention boundary**：哪些 upstream-solved layer 不得無新 evidence 重寫；
- **Context expansion trigger**：何時才需要深入 upstream internals，例如 upstream bug evidence、version upgrade、contract conflict、security/failure analysis、integration test 指向 upstream boundary。

一般原則：

- **不要為了「變成自己的」而重寫成熟 upstream。** Integration 已正常工作時，implementation cleanup / rewrite 必須有 correctness、performance、resource、security、maintainability 或其他 material evidence；不能只為降低表面 dependency 或 source ownership 感而把 upstream重新實作一次。
- Ordinary feature / maintenance task 若只碰 project-owned gap，預設先讀 thin integration contract 與直接相關 project code；不因 upstream repository 可讀就全文載入。
- Thin contract 是 routing / ownership / integration boundary，不是把 upstream README / source 再複製一份。需要 upstream 詳情時沿 provenance / stable pointer bounded-read 原始 authority。
- Dependency upgrade、upstream API change 或 evidence 顯示 current thin contract 不再成立時，重新做 bounded upstream reconciliation，更新 contract 後再收斂 Context。
- 若 upstream 很小、API 本來就極薄，或每次工作確實必須理解其 internals，則不為形式建立額外 wrapper 文件；本 gate 的判斷標準是**是否實際降低後續 end-to-end retrieval / reasoning cost而不犧牲 correctness**。

核心原則：**Reuse saves implementation cost only if adopted upstream does not become permanent default Context. Preserve a thin local contract; make upstream internals condition-triggered.**

## Research Write Allowlist

Lifecycle 啟用後，ChatGPT 可在 project 明確 allowlist 內直接建立／更新 pre-implementation knowledge artifact，例如：

- external reference / source dossier / provenance；
- research synthesis、technology comparison、unknown / revisit trigger；
- requirement discovery / constraint baseline；
- 尚未進 implementation 的 architecture / protocol / integration decision；
- Reuse / Adapt / Gap Map 或等價 reuse synthesis；
- project bootstrap dossier；
- 一般既有 coordination / Cold / evidence surfaces（只有 project 同時明確列入時）。

這些 artifact 可以成為 canonical project documentation，但 authority 仍由 project governance / owner 定義；ChatGPT 寫得進去不代表其內容自動正確，也不代表取得 implementation authority。

### 不允許的 direct-write

即使在 `research-bootstrap` lifecycle，下列項目也**不會只因 research lifecycle 本身**取得 ChatGPT direct-write authority；若 selected Project AI mode + project lower-level governance／current Task/Stage 另有明確、更高的合法 maintenance authority，則依該 authority處理：

- production / application / firmware source；
- executable tests / test harness；
- build scripts、tooling、package / dependency / lock files；
- workflow / CI / release / deployment；
- generated artifact / vendor dependency；
- runtime secrets、credential、private raw evidence；
- 已進 implementation lifecycle、由其他 maintainer actor擁有的 implementation artifact。

`Research write authority ≠ source implementation authority ≠ execution authority。`

## Canonicalization Discipline

Research 階段允許 ChatGPT 直接形成 durable project knowledge，因此要避免把 temporary notes、raw search dump 和 canonical conclusion 混成同一層：

`Source / provenance → bounded research synthesis → confirmed premise / decision → canonical owner`

- raw source dump 預設不是 current architecture authority；
- confirmed durable fact 應依 `INFORMATION_INTEGRITY.md` 的 Durable Confirmed Fact Ownership Guard 進合理 factual owner；
- derived comparison / synthesis 不得冒充 source authority；
- architecture decision 尚未 freeze 時，清楚標記 provisional / open question / revisit trigger；
- 已 canonicalized 的 conclusion 不要在 TASKS / evidence / research note 再維護第二份完整 mutable truth。

## Exit / Handoff Gate

`research-bootstrap` 不是永久寬鬆 lifecycle。當第一個 implementation Stage 準備進入正式 source mutation lifecycle時，應做 bounded transition；是否 handoff 以及 handoff給誰，由 current `Project AI mode`、`REPOSITORY_EXECUTION.md` 的 lower-level actor/path-action authority與 `CHATGPT_WORKFLOW.md` 的 Actor Admission共同決定，而不是由 research lifecycle預設Codex：

`research-bootstrap → reconcile current research / architecture → close material Reuse / Adapt / Gap decisions → freeze minimum implementation premise → admit Hot implementation work → close research-bootstrap write profile as appropriate → select lowest-sufficient authorized implementation actor inside current Project AI mode → execute / handoff`

退出前至少確認：

- implementation 所需的 current requirements / architecture premise 有唯一可找到的 canonical owner；
- 對 material mature capabilities 已完成最低充分 reuse discovery，Reuse / Adapt / Gap 結論可被 selected implementation actor 找到；
- unresolved research 有明確 status / trigger，不冒充已決定事項；
- first implementation task 的 goal / completion / exclusions / evidence pointers 足夠，且明確指出 upstream reusable boundary 與 project-specific implementation gap；
- 對預計採用的 material upstream，已決定 integration completion 後 thin local contract 的 owner / destination，讓 implementation 完成後可以收斂成 Post-Adoption Context Closure，而不是永久把 upstream internals 放在 default Context；
- project governance 將 `Research bootstrap lifecycle` 標為 inactive／closed或等價狀態，並依仍需保留的 research責任收斂或保留 Research Write Allowlist；**退出 research-bootstrap 不會自行切換 `Project AI mode`**；
- 退出後任何 actor都不因曾在 bootstrap 期間擁有research write authority，就自行推導更廣的source/tests/docs authority；implementation authority仍來自current Project AI mode + repository lower-level governance。

若 implementation 已開始但後續又需要新研究，ChatGPT仍可 read/research；是否重新取得 research path direct-write 依 current project governance，不因歷史 lifecycle 自動恢復。每個這類 responsibility transition 仍應依 `Stage-Transition Actor Revalidation Gate` 重新判斷最低充分 actor，不因 implementation lifecycle 已啟用就把 research/evidence work 自動交給上一個implementation actor。

## Cost / Workflow Rationale

本 lifecycle 的目的不是偏好或排除某個 implementation actor，而是消除開案早期低價值的搬運：當 ChatGPT 本來就是 reference retrieval、analysis、synthesis 的主要 actor 時，不需要為了把同一份 research conclusion 寫進 repository，再額外建立不必要的 handoff、重載 Context、產生 commit-only 工作。

Reuse 的成本收益也不只看第一次少寫多少 code；若 adopted upstream 之後每個 implementation task 都被迫重讀大量 internals，長期 Context / reasoning cost 仍可能很高。完成 integration 後應把 ordinary work 收斂到 thin local contract + project-owned gap，只有 trigger 成立才展開 upstream internals。

同樣地，actor inertia 也會增加成本：一個前一 Stage 使用某 actor 的長期 project chat，如果後續 research / fixture / evidence closure仍機械式 handoff給同一 actor，就會重複載入不必要的 implementation Context。Stage transition 時重新選最低充分actor，是 resource control的一部分。

核心分工先由 `Project AI mode` 決定 participating AI profile，再由 project governance縮窄各 lifecycle 的實際 authority；research lifecycle本身不另建 actor topology：

- **Research/bootstrap phase**：本 lifecycle只授予明確 allowlist內的 ChatGPT research / synthesis direct-write；
- **Implementation phase**：`ChatGPT-Only` 不引入Codex，由ChatGPT在project實際授權範圍內執行或STOP；`ChatGPT+Codex` 才可依current governance／Stage把指定implementation responsibility交給Codex／coding-agent executor。Human、CI與其他非AI actor仍依project governance參與，但不形成第三種Project AI mode。

核心原則：**Project AI mode只有 `ChatGPT-Only | ChatGPT+Codex`；`research-bootstrap` 只是可選 lifecycle/write profile。Write authority follows explicit project governance and current responsibility；研究階段減少無意義 handoff，實作階段在selected mode內維持清楚authority boundary；Reuse後再收斂default Context，且每次responsibility transition重新選最低充分actor，才真正降低end-to-end AI development cost。**
