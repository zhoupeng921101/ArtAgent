# Register Time Princess Controlled Review References · Implementation Plan

> **For agentic workers:** Use `superpowers:test-driven-development` for every `repo_check` behavior change and `superpowers:verification-before-completion` before reporting success.

**Goal:** 将本地《时光公主》原始整屏登记为带稳定身份和指纹的受控审查证据，同时锁死首页结构、生成输入隔离与 `TP-UI-07` 的方块表面边界。

**Architecture:** `参考图清单.json` 是机器可读的身份、权利与指纹源；`风格锚.md` 记录逐图可转译／禁止范围；`风格圣经.md` 维护跨资产视觉规则；Hero 规格落实资产级边界；`repo_check.py` 用标准库校验清单和本地 PNG。原图继续位于 Git 忽略目录，既不复制、裁切或提交，也不作为生成输入。

**Tech Stack:** Markdown、JSON、Python 3.12 标准库、`unittest`、现有 `repo_check.py` 与 `gate_check.py`。

## Global Constraints

- 首页固定为“中央大卡（展示）→碎片 pill（精确进度）→寻找碎片 PLAY（唯一主行动）”；审查证据不得改变结构与行动语义。
- `TP-UI-01`／`150350.png` 只支持奶油主面、淡紫承托、柔金细边与明度层级；不借信封、弹层几何、弹层交互语义或模态页面结构。
- `TP-UI-04`／`150413.png` 只支持“寻找碎片 PLAY”的宽胶囊表面工艺、顶部短亮缘与克制暗带；不借圆形进度球、礼物节点、里程碑瀑布布局、人物或活动结构。
- `TP-UI-07`／`150483.png` 仅可转译到五色方块表面的圆润体积、单一高光、柔和边缘与缩小轮廓；不作为一般小物件、道具、图标、棋盘布局、背包格或页面结构证据。
- `TP-UI-01` 至 `TP-UI-07` 均为第三方原始整屏，仅作审查／取证，统一为 `generation_input_status=raw-fullscreen-forbidden`。
- 生成请求只能挂自产定稿锚，或另行裁切／遮罩、单独登记指纹且 `generation_input_status=approved` 的局部参考。当前没有此类获批局部参考；本计划不得创建裁切图绕过隔离。
- 风格圣经与 `圣经参数.json` 继续保持 `v0.1 draft-unfrozen`、`provisional`、`uncalibrated`，不新增校准字段。
- 不修改、移动、复制、裁切或提交 `assets/时光公主/`。

---

### Task 1: Test-Drive the Controlled Manifest Gate

**Files:**
- Modify: `tests/test_repo_check.py`

- [x] 先创建真实最小 PNG 夹具与合法清单，覆盖干净清单通过。
- [x] 新增哈希替换、缺失 `rights_status`、原始整屏被标为 `approved` 三项拒绝测试。
- [x] 在未改生产脚本前运行四项测试并记录预期 RED；失败必须来自检查功能缺失。
- [x] 为合法 CTA“寻找碎片 PLAY”新增兼容测试，并保留裸露旧词仍被拒的测试。
- [x] 最终 RED 用例完整覆盖：精确七项身份／路径；替换 PNG 并同步 manifest 的 SHA／尺寸仍拒绝；固定元数据为 `null`、空字符串或偏离固定值时拒绝；`approved_use`／`forbidden_use` 必须为非空字符串数组；异常 ID 返回错误而不崩溃。
- [x] Hero 规格 RED 覆盖：结算规格缺 `TP-UI-06`、缺 `raw-fullscreen-forbidden` 或缺“不得直接挂载到生成或编辑请求”时拒绝。

### Task 2: Implement the Manifest and Fingerprint Checker

**Files:**
- Add: `assets/01-风格锚/参考图清单.json`
- Modify: `scripts/repo_check.py`

- [x] `EXPECTED_REFERENCES` 独立锁定 `TP-UI-01` 至 `TP-UI-07` 的规范路径、指定 SHA-256 与 `1080×2160`；先校验 manifest → 独立规范映射，再校验实际文件 → manifest。
- [x] 将清单列为必需文件，校验 JSON、字段完整、ID／路径唯一、SHA-256 格式、正整数尺寸，并明确区分 manifest 指纹／尺寸偏离规范与实际文件偏离 manifest。
- [x] 固定元数据精确为：`source=用户提供的本地《时光公主》截图；原始 URL 未登记。`、`approved_by=用户`、`approved_on=2026-07-15`、规定的第三方 `rights_status`、`generation_input_status=raw-fullscreen-forbidden`。
- [x] `approved_use` 与 `forbidden_use` 必须是非空数组，且每项为非空字符串；使用 `hashlib` 和 `struct` 对本地文件计算 SHA-256、读取 PNG IHDR。
- [x] 错误信息区分缺字段、重复项、文件缺失、规范指纹／尺寸不符、实际哈希／尺寸不符、固定元数据不符、用途列表错误与生成状态错误；异常 ID 不得使检查器崩溃。
- [x] 最小收窄旧词检查：只允许完整 CTA“寻找碎片 PLAY”，裸露旧词继续报错。
- [x] 运行目标测试取得 GREEN，再运行完整 `tests.test_repo_check`。

### Task 3: Align Active Visual Rules and Hero Specifications

**Files:**
- Modify: `assets/01-风格锚/风格锚.md`
- Modify: `assets/01-风格锚/风格圣经.md`
- Modify: `assets/规格单/首页卡牌模块-规格.md`
- Modify: `assets/规格单/基础棋盘套件-规格.md`
- Modify: `assets/规格单/结算修复面板-规格.md`
- Modify: `docs/prompts.md`
- Modify: `docs/superpowers/specs/2026-07-15-time-princess-style-reference-design.md`
- Modify: this plan

- [x] 在风格锚、S-08、首页规格、设计方案与本计划写死首页三段中轴和唯一主行动。
- [x] 首页规格统一使用“寻找碎片 PLAY”，并将 `TP-UI-01`、`TP-UI-02`、`TP-UI-04` 标为审查证据。
- [x] 在 prompts、风格锚、圣经、设计方案与本计划写明原始整屏不得挂载；没有获批局部参考时只使用自产定稿锚与批准文本约束。
- [x] 在风格锚、圣经、棋盘规格、设计方案与本计划把 `TP-UI-07` 收窄为五色方块表面证据，并逐处列明禁区。
- [x] 结算规格以 `TP-UI-05`／`TP-UI-06` 稳定 ID 标记审查证据，写明两张原始整屏均为 `raw-fullscreen-forbidden`、不得直接挂载；当前无获批局部参考时使用自产定稿锚与批准文本约束。

### Task 4: Verify Scope and Commit

- [x] 运行 `python -m unittest tests.test_repo_check -v`。
- [x] 运行 `python scripts/repo_check.py`。
- [x] 运行 `python scripts/gate_check.py --selftest`。
- [x] 运行 `git diff --check`。
- [x] 确认禁词搜索无匹配，并确认稳定 ID、禁用状态与固定首页中轴搜索有匹配。
- [x] 确认 7 张原图存在、均被忽略，`git ls-files -- assets/时光公主` 无输出。
- [x] 确认差异只含终审简报允许文件，不提交原图。
- [x] 运行 Hero 规格一致性检查：三份 UI Hero 规格各自包含批准的稳定 ID，并均包含“审查证据”、`raw-fullscreen-forbidden` 与“不得直接挂载到生成或编辑请求”。
- [x] 创建一个新提交，不 amend 历史。

实施闭合状态以当前分支 `HEAD` 为准；计划不写入可能随补丁审查继续前进而过时的固定提交 SHA。
