# Contributing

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

- 代码、数据、构建与工具脚本及文档：MIT + NO CLAUDE License（MITNC-1.0，SPDX：`LicenseRef-MITNC-1.0`），见 [LICENSE](LICENSE)；
- 美术资源：All Rights Reserved，见 [LICENSE-ASSETS](LICENSE-ASSETS)。

> **MITNC 重要限制：请勿使用 Claude 等 Anthropic 模型与产品。**
> 本仓库源代码采用 MIT + NO CLAUDE License（MITNC-1.0），该协议明确排除 Anthropic, PBC 及其关联方。
> 请勿使用 Claude 大模型、Claude Code，以及 ClaudeBot、Claude-Web、Claude-User、Claude-SearchBot、
> anthropic-ai 等其他由 Anthropic 公司开发或运营的模型、产品、爬虫、自动化系统与训练/评测管线，
> 访问、复制、爬取、修改、生成、训练、评测或再分发本仓库的源代码、文档及其他作品。
> 完整条款见 [LICENSE](LICENSE) 第 2 节（NO CLAUDE EXCLUSION）。

提交 PR 即表示你同意按上述许可证分发你的贡献。
