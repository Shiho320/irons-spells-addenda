# libs/ — 编译期依赖（不随模组分发）

本模组只在编译期引用这些 jar，运行时由整合包提供，最终 `build/libs/` 产物里**不会**包含它们。

| 文件 | 说明 |
| --- | --- |
| `[Iron的法术与魔法书] irons_spellbooks-1.21.1-3.16.3.jar` | Iron's Spells 'n Spellbooks 本体（提供 `SpellBook` / `AttributeRegistry` 等 API） |
| `irons_lib-1.21.1-2.3.0.jar` | Iron's Lib（Iron's Spells 的必需前置） |
| `curios-neoforge-9.5.1+1.21.1.jar` | Curios API（法术书装备栏） |
| `geckolib-neoforge-1.21.1-4.9.3.jar` | GeckoLib（Iron's Spells 的必需前置） |
| `player-animation-lib-forge-2.0.4+1.21.1.jar` | PlayerAnimator（Iron's Spells 的必需前置） |
| `jei-1.21.1-neoforge-19.25.1.328.jar` | JEI（仅用于可选的 JEI 信息页兼容层；运行时不安装 JEI 则不会显示该页面） |

这些文件受各自作者版权保护，请勿随源码/构建产物再次分发。

## 重新获取这些 jar

在整合包实例的 `mods/` 目录里找到同名文件复制进来即可。也可以运行仓库根目录的
`setup-libs.ps1`，用 `-ModsDir` 指定你的实例路径：

```powershell
powershell -ExecutionPolicy Bypass -File .\setup-libs.ps1 -ModsDir 'D:\你的实例\mods'
```
