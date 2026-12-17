# 斯翠海文 · Blender 建模协作说明

## 1. 首次生成 `.blend` 和 `.glb`
把下面命令里的 `/path/to/blender` 换成你电脑上 Blender 可执行文件的路径即可：

```bash
/path/to/blender --background --python strixhaven/blender/build_central_campus.py
```

运行后会生成：
- `strixhaven/blender/strixhaven_central.blend`：分好 7 个集合（Collection）的可编辑工程文件；
- `strixhaven/assets/central_campus.glb`：网页自动加载的轻量化 3D 场景。

## 2. 在 Blender 里手工微调后的同步方式
你在 Blender 里随便移动建筑、修改尖塔、微调机位后，有两种方式同步到网页：
1. **一键命令行导出**：保存 `strixhaven_central.blend` 后运行（或让我帮你跑）：
   ```bash
   /path/to/blender strixhaven/blender/strixhaven_central.blend --background --python strixhaven/blender/export_glb.py
   ```
2. **手动导出 / 拖拽预览**：在 Blender 里 `File → Export → glTF 2.0 (.glb)` 覆盖到 `strixhaven/assets/central_campus.glb`；或者直接把导出的 `.glb` **拖进打开的浏览器页面**就能即时预览效果！

## 3. 命名即交互规范（网页自动识别）
在大纲视图（Outliner）里保留这些前缀，网页端会自动绑定动画与交互：
- `POI_<名称>`：景点卡片的锚点位置（如 `POI_Biblioplex`、`POI_Stadium`）
- `CAM_<名称>`：点击该景点时相机的理想落点（如 `CAM_Biblioplex`）
- `FLOAT_<名称>`：自动缓慢上下呼吸悬浮（晨曦之弓浮石、浮云、竞技场悬浮塔、火炬火焰）
- `SPIN_<名称>`：自动缓慢自转（大图书馆核心的 Snarl 与黄金星环）
