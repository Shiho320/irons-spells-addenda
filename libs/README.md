# libs/ — 编译期依赖（不随模组分发）

本模组只在编译期引用这些 jar，运行时由整合包提供，最终 `build/libs/` 产物里**不会**包含它们。

| 文件 | 说明 |
| --- | --- |
| `[Iron的法术与魔法书] irons_spellbooks-1.21.1-4.0.1.jar` | Iron's Spells 'n Spellbooks 本体（1.2.0-beta-2 的编译目标；同一 JAR 运行时兼容 3.16.5 与 4.0.1） |
| `irons_lib-1.21.1-2.5.1.jar` | Iron's Lib（Iron's Spells 4.0.1 的必需前置；3.16.5 可使用 2.3.0） |
| `skillcasting-1.21.1-1.0.1.jar` | Skillcasting（Iron's Spells 4.0.1 新增的必需前置；只在 4.x 加载） |
| `curios-neoforge-9.5.1+1.21.1.jar` | Curios API（法术书装备栏） |
| `geckolib-neoforge-1.21.1-4.9.3.jar` | GeckoLib（Iron's Spells 的必需前置） |
| `player-animation-lib-forge-2.0.4+1.21.1.jar` | PlayerAnimator（Iron's Spells 的必需前置） |
| `jei-1.21.1-neoforge-19.25.1.328.jar` | JEI（仅用于可选的 JEI 信息页兼容层；运行时不安装 JEI 则不会显示该页面） |

这些文件受各自作者版权保护，请勿随源码/构建产物再次分发。

> 同一时间 `libs/` 里每个模组只保留一个版本的 jar。需要复测 3.x 时，把 3.16.5 本体、
> Iron's Lib 2.3.0、GeckoLib 4.7.5.1 与 PlayerAnimator 2.0.1 放到单独的测试实例（不装 Skillcasting），
> 不要把旧 jar 再放回编译目录；主源码只针对 4.0.1 编译，3.x 兼容路径运行时按类是否存在自动选择。
> 本构建已用该精确组合跑过 124 项跨版本检查，见 `docs/validation.md`。

## 重新获取这些 jar

在整合包实例的 `mods/` 目录里找到同名文件复制进来即可。也可以运行仓库根目录的
`setup-libs.ps1`，用 `-ModsDir` 指定你的实例路径：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\你的实例\mods'
```
