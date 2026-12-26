# 工具脚本说明（自包含，不依赖前一位 AI 的绝对路径）

依赖：`pip install numpy scipy pillow`（WorkBuddy 沙箱一般已预装）。

| 文件 | 主要函数 | 用途 |
|---|---|---|
| `common.py` | `save512(im)` → `(bytes, mode)`；`resize_premul`；`normalize` | 预乘 alpha 高质量缩放；导出 512×512 且 ≤512KB（超限时 256/128 色量化） |
| `matte_util.py` | `matte_bg(im, tol)`、`crop_alpha`、`fit_square` | 去掉生成器纯色背景（只去与画布外边缘连通的背景，不自动挖内孔以免误伤本体）+ 去蓝灰毛边 |
| `deglaze_lib.py` | `deglaze_pro(im, rim_px, strength)`、`clear_outer_shadow(im, max_ring)`、`normalize_canvas`、`save_pair` | **白色实体保护版去釉**：只用内缩 24px 本体色替换外圈磨圆白亮釉边、彩色面釉斑柔化，**纯白本体不压灰**；清外圈低饱和灰影（只动外环不动本体） |
| `layer_tools.py` | `rgba_over`（标准 alpha over 合成）、`matte_lin`、`aa_circle`、`fit_circle_upper_points`（避灰影拟合正圆）、`carve_holes_by_bgcolor`（把 AI 画成背景色的提手洞/圆孔强制挖透明）、`render_mobo_layered`（mobo 三层合成示例） | 分层拆解与重合成、几何规整、强制通孔镂空 |

## 快速示例
```python
from PIL import Image
from common import save512
from deglaze_lib import deglaze_pro, clear_outer_shadow, normalize_canvas
from layer_tools import carve_holes_by_bgcolor

# 1) 去釉保形（文字标志不变灰）
im = Image.open("src_2048.png").convert("RGBA")
out = deglaze_pro(im, rim_px=24, strength=1.1)
out = clear_outer_shadow(out)
out = normalize_canvas(out, 2048, 0.96)
b, mode = save512(out)
open("out_512.png", "wb").write(b)

# 2) AI 生成的工具箱提手洞被涂成背景色 -> 强制镂空
fixed = carve_holes_by_bgcolor(im, bg_rgb=(220,227,236), tol=30, y_max_ratio=0.36, min_area=800)
```

| `fetch_icons.py` | 命令行运行：`python3 fetch_icons.py --pkg <包名> --batch <批次子串> --size <512|2048|native|both|all> --out <目录>` | 免 token 从仓库 `icons_library/INDEX/manifest.json` 筛选图标并并发下载单张 512 或 2048，自动 MD5 校验（适合方式 B 按需拉取单枚或某代旧版） |
