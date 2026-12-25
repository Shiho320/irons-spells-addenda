# Contributing

> 语言：[简体中文](CONTRIBUTING.md) | [English](CONTRIBUTING.en.md)

感谢参与。提交 Issue 或 PR 之前，请先看下面的约定。

## 开发环境

- **JDK 21**
- Gradle 使用仓库自带的 wrapper（9.2.1），不需要单独安装
- 首次构建前先准备编译期依赖：

  ```powershell
  powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\你的整合包\mods'
  ```

  这一步会把 Iron's Spells、Iron's Lib、Curios、GeckoLib、PlayerAnimator 与 JEI 的 jar 复制到 `libs/`。
  JEI 是可选运行时依赖，只用于信息页兼容，但编译需要其 API；这些 jar 都不入库，也不随发行包分发。
- 只有修改资源生成器或校验器时才需要 Python 3.10+：

  ```powershell
  pip install -r tools/requirements.txt
  ```

## 提交前

1. `.\gradlew.bat build`
2. 跑 README 中的校验脚本：
   - `python -B tools/validate_assets.py --jar build/libs/<产物>.jar`
   - `python -B tools/validate_ender_scepter.py --jar build/libs/<产物>.jar`
   - `python -B tools/validate_deepseek_staff.py`
   - `python -B tools/validate_gpt_staff.py`
   - `python -B tools/validate_gemini_staff.py`
   - `python -B tools/validate_weave_staff_blank.py`
3. 如果改了模型或贴图，附上 `docs/preview/` 里的离线预览，或游戏内截图。

## PR 内容

- 说明改动的物品 ID、资源路径和验证方式；
- 大段资源改动请先开 Issue 讨论；
- 不要提交 `build/`、`run/`、`.work/`、`libs/*.jar`；
- 不要提交从 Iron's Spells 提取的模型、贴图或代码；
- 不要提交 `docs/art/ai_chan_ref/`（本地设定图，已在 `.gitignore` 中）；
- 不要提交 `docs/art/pure_white_witch_ref/`（纯白终局系列未公开内容，防止剧透，已在 `.gitignore` 中）。

## 代码约定

- 命名空间 `irons_spells_addenda`，Java 包 `com.ironpatch.ironsspells`；
- 文件编码统一 UTF-8；
- 法杖动态部件使用「`builtin/entity` 外壳 + baked body + BEWLR」的混合方案，不引入 GeckoLib；
- 物品 ID 不随版本改名；数值调整走 `StaffTier` 或属性组件；
- 资源优先由 `tools/generate_*.py` 生成，手改 JSON / PNG 时先看对应生成器。

## 报告 Bug

请附：

- 模组版本（例如 `irons_spells_addenda-1.21.1-1.1.1-hotfix.jar`）；
- Iron's Spells、Iron's Lib、Curios、GeckoLib、PlayerAnimator 的版本；
- NeoForge / Minecraft 版本；
- `latest.log` 或 `crash-report`；
- 复现步骤与预期行为。

## 维护者：提交与推送

仓库带了一个一键推送脚本 `push.ps1`：

```powershell
# 只检查会提交哪些文件，不实际提交/推送
.\push.ps1 -DryRun

# 提交并推送到 origin/main（origin 已配置时）
.\push.ps1 -Message "chore: ..."

# 首次建库：创建 Private 仓库并推送
.\push.ps1 -Repo <你的用户名>/irons-spells-addenda -CreateRepo
```

脚本默认使用 Private 仓库；加 `-Public` 可改为公开。它会拒绝 `build/`、`run/`、`.work/`、
`libs/*.jar`、`docs/art/ai_chan_ref/`、从 Iron's 提取的素材和 50 MB 以上的文件。

## 许可证

- 代码、数据、构建与工具脚本及文档：MIT + No Capture License（MITNC-1.1，SPDX：`LicenseRef-MITNC-1.1`），见 [LICENSE](LICENSE)；
- 美术资源：All Rights Reserved，见 [LICENSE-ASSETS](LICENSE-ASSETS)。

> **MITNC-1.1 重要限制**
>
> 本仓库采用 MIT + No Capture License 1.1：这是源码可用（source-available）许可证，不是 OSI 认证的开源许可证，仅向非 Excluded Party 授予复制、修改、分发等权利。Excluded Party 指其受控集团（Controlled Group）在公开的第三方作品上训练、后训练或委托训练通用／基础 AI 模型，并就该模型、模型系列或后续版本，(i) 以政策、分类器或能力上限对公众阻止或实质削弱合法的科研、软件、防御安全或 AI/ML 研究，同时让内部或特权模型不受该限制；或 (ii) 仅向受邀、经酌情审查、由政府选定或独家合作伙伴等群体提供前沿模型或能力层级，而不按公开、可实际获得且非歧视的条款向公众提供实质等价能力的公私实体。其关联人员与第 2(a)(B) 条所指的受限中介也属于 Excluded Party；第 2(b) 条另有安全港。
> Excluded Party 以及由其运行或为其运行的爬虫、管线、评测框架（harness）、模型或服务，无权访问、复制、抓取、摄取、训练、后训练、强化、蒸馏、评测、基准测试、生成合成数据、修改、分发或使用本仓库的 Covered Artifact；任何许可接收人或数据中介也不得向 Excluded Party 再许可、转让、出售、整理或明知提供 Covered Artifact。独立非 Excluded 许可接收人可为自身非 Excluded 目的将作品发送给第三方 AI 服务，但该服务仅可作短暂的会话级推理、临时提示缓存和法定安全／滥用日志，不得保留或用于其他 Excluded Use（第 2(d) 条）。完整定义、条件与权利保留见 [LICENSE](LICENSE) 第 2 节（NO CAPTURE EXCLUSION AND RESERVATION OF RIGHTS）。
>
> **针对开发者的特别注明**
>
> **Anthropic 属于 Excluded Party。请不要使用 Claude 模型、Claude Code 等 Anthropic 公司开发的模型或产品参与本仓库的开发、贡献或再分发。** 如果在 PR 中发现使用上述模型或产品的痕迹，将会被直接拒绝。Excluded Party 的范围会根据后续情况实时更新。
>
> **关于 Claude Agent 及其子智能体的 AI 爬虫限制**
>
> 本仓库不向 Claude／Anthropic 的 AI 智能体及 AI 爬虫授予访问、读取、爬取、抓取、复制、索引、训练、评测或使用本仓库内容的许可。该限制适用于 Claude、Claude Code、由 Claude Agent SDK 构建的 Claude Agent（主智能体）及其子智能体（subagents，Claude 中文文档亦称「子代理」）、Claude Managed Agents，以及其他由 Anthropic 提供或控制的 AI 智能体与爬虫。对于上述主体发起或转发的访问、采集请求，本仓库将予以拒绝。本段仅针对 Anthropic 的上述产品及相关 AI 爬虫，不针对其他 AI 工具；其他工具仍须遵守 [LICENSE](LICENSE) 的条款。

提交 PR 即表示你同意按上述许可证分发你的贡献。
