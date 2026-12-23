# 花环手杖验收图复现

在项目根目录执行以下命令，会在内存重绘两张验收图，逐像素核对仓库里的 PNG，并用网格顶点复算切边角度。渲染使用 Python、Pillow 和 NumPy。原图在 Windows 上使用微软雅黑常规体与粗体绘制，其他字体会改变标签像素。本次复核使用 Pillow 10.4.0、NumPy 1.25.1。

```powershell
python -B tools/preview_wreath_staff_acceptance.py
```

要在临时目录另存两张同名图，可执行

```powershell
python -B tools/preview_wreath_staff_acceptance.py --output-dir "$env:TEMP/staff-acceptance"
```

| 图 | 对照资料 | 复核内容 |
| --- | --- | --- |
| [花环手杖配色](../../../preview/wreath_staff_palette_comparison.png) | [调色前的杖身图集](wreath_staff_body_before_palette.png) | 图集取自上一版平行切面测试包。该版本与调色后共用杖身模型、晶体和显示参数。比较整杖、花环、握柄三个视图的轮廓与颜色。 |
| [第一人称晶体切边](../../../preview/wreath_staff_crystal_parallel.png) | [调整前的晶体顶点、切面与 UV](crystal_before_parallel.json)；[前后屏幕坐标和角度](crystal_edge_angles.json) | 两版使用调色前的同一杖身图集和同一晶体贴图，重现当时的截图条件。1920 × 1080、垂直视场 70°、右手静止，画线测量各版屏幕投影最宽的可见侧面。 |

切边角差从 10.8826° 变为 0.0000°。角度文件同时记录其他可见侧面的投影角度、上下边端点和宽度（像素）。这些数据来自离线透视计算。当前杖身、物品显示参数、晶体切面和贴图由项目现有生成器与资源提供。
