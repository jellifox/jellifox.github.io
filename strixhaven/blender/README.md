# 斯翠海文 · Blender 建模与导出说明

## 一键生成 `.blend` 与 `.glb`
```bash
"/Users/changshuang/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" \
  --background --python strixhaven/blender/build_full_campus.py
```

运行后会生成：
- `strixhaven/blender/strixhaven_campus.blend`：完整六大校区可编辑工程文件；
- `strixhaven/assets/strixhaven_campus.glb`：Draco 压缩后的网页端 3D 场景。

## 模块结构
- `build_full_campus.py`：主入口、地形与水系、中心校区、五大学院标志建筑与导出；
- `build_campus_life_and_halls.py`：中央三一教学楼、巴洛克宿舍、集市与五院教学楼/宿舍；
- `build_landscape_and_roads.py`：连续斜接道路与石阶、6 处圆形枢纽广场、海港/水渠边界与林带；
- `build_college_character.py`：各学院专属建筑周边生活细节；
- `build_park_details.py`：全岛 13 处学院主题空地小景（12 个静态合批网格）；
- `generate_material_swatches.py`：生成 `assets/materials/` 下的 6 套风格化材质贴图。

## 命名即交互规范（网页自动识别）
- `POI_<名称>` / `CAM_<名称>`：景点卡片锚点与镜头落点；
- `FLOAT_<名称>`：缓慢悬浮动画（晨曦之弓浮石、狂风怒区碎石等）；
- `SPIN_<名称>`：缓慢自转动画（Snarl 核心、量析浮环、狂风气旋等）；
- `WATERFALL_<名称>`：动态瀑布着色器。
