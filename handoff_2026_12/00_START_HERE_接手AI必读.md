# 00 · 接手 AI 必读（SmartisanOS 图标重绘项目 · 跨账号交接入口）

> **你是谁**：你是接手「锤子 SmartisanOS 风格图标重绘」项目的**新号 WorkBuddy**。你与前一位 AI **不在同一个账号、也不在同一个沙箱**，前一位 AI 沙箱里的 `/workspace` 文件**你看不到**。
> **本项目的全部交接文档、工具脚本、参考图，以及全部图标（最新重绘、多风格备选、历代旧版本、官方原版、干净素材、高清化，512px 与 2048px 双尺寸）都已经上传到 GitHub 仓库 `ODDSTEP/smartisan-icon-design-research` 里。** 公开仓库，读取和下载**全部免 token**。
>
> **重要提醒（方式 B 用户已选）**：用户选择了**方式 B**——不向你本地传 zip 文件，只给你这段交接文字和 GitHub 链接，**一切材料由你自己从 GitHub 拉取**。请**严格按照下面第 3 节的「方式 B 拉取步骤」执行**。

---

## 1. 一句话现状（先记住这句）

- 图标重绘已完成十余轮迭代，最新交付给用户的是 **终版12**（`Smartisan图标_终版12_新规范重绘_512px`，共 92 枚 512px 图标；对应 92 枚 2048px 母版也已入库）。
- 全量可回溯图标库在仓库 `main` 分支的 **`icons_library/`** 目录：**工作树共 2512 个 PNG 文件**（git 按内容去重后 1659 份唯一图像），包含终版12 全套 512/2048、V13/V12 版本、第一版 42 图标到终版11 的各代历史重绘（含带阴影组、IQ 齿轮备选、胖次 00～03 各代备选）、官方原生原图、干净素材、等比 512/2048 原版、两批不同的高清化以及皮皮喵历史差异原图/高清化。
- **当前停在「用户刚收到终版12 与 GitHub 全量同步，还没给出对终版12 图标本体的下一轮修改反馈」这一步**。用户接下来很可能直接对终版12 提局部修改意见，或指定从某个旧版本回溯重做。
- **最高纪律**：用户点名的才改，没点名的**一个像素都不要动**；先复述确认意图再动手；绝不用全局模板把一批图标重跑一遍。

---

## 2. 安全红线（务必逐字遵守）

1. 本仓库是 **公开仓库（Public）**。
2. **绝对禁止把 GitHub token 写进任何脚本、Markdown、git commit message 或提交内容里**。旧历史对话里出现过的明文 token 已在文档中脱敏为 `ghp_***`，不要尝试使用占位符。
3. **不要删旧提交、不要强推（禁止 `git push --force`）、不要删仓库里已有的旧版文档或旧 Release 附件**——用户明确要求旧标准、旧版本全部保留。
4. 往 GitHub 写东西（push / 上传 Release）时才需要 token，**当场向用户索要**，通过环境变量临时使用，用完不写进任何项目文件。只下载、只读文档**不需要 token**。

---

## 3. 第一步：从 GitHub 拉取文档、脚本与图标（方式 B 专用 · 全部免 token）

> **千万不要做两件事**：
> 1. **不要执行 `git clone https://github.com/...` 全量克隆，也不要下载 `archive/refs/heads/main.zip`**——仓库 `main` 现在有全部图标 512+2048 母版与早期历史分卷，整仓约 2.4GB，全量拉取又慢又没必要。
> 2. **不要下载旧 Release `v12-handoff-20261226` 里的 `handoff_package_local.zip`**——那是第一次交接时打的历史快照，**不含后来新增的 `07_标准演变与弯路复盘档案` 和最新图标库索引**。旧包按用户「旧版保留」原则继续留在那里存档，但干活请按下面方式拉最新文件。

### 3.1 拉取最新交接文档、工具脚本与参考图（总共约 30MB，秒下）

下面这段脚本只下载 `handoff_2026_12/` 里的文档/工具/参考图和 `icons_library` 的索引清单（不下载整仓大图），文件名和目录结构自动保持：

```bash
mkdir -p ~/smartisan_work && cd ~/smartisan_work

python3 - <<'PY'
import json, os, urllib.request, concurrent.futures

API = "https://api.github.com/repos/ODDSTEP/smartisan-icon-design-research"
def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.88"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))
def get_bin(url):
    req = urllib.request.Request(url, headers={"User-Agent": "curl/7.88"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()

# 递归列出 handoff_2026_12 目录所有文件（用 git trees API，一次拿全）
tree = get_json(f"{API}/git/trees/main?recursive=1")["tree"]
wanted = []
for item in tree:
    p = item["path"]
    if item["type"] != "blob":
        continue
    if p.startswith("handoff_2026_12/") and not p.endswith(".pyc"):
        wanted.append(p)
    if p == "icons_library/README_图标库总览与回溯指南.md" or p.startswith("icons_library/INDEX/"):
        wanted.append(p)
    if p == "SMARTISAN_REDRAW_METHODOLOGY_V3.md":
        wanted.append(p)

print(f"待下载文档/脚本/索引文件数: {len(wanted)}")
def dl(p):
    raw = "https://raw.githubusercontent.com/ODDSTEP/smartisan-icon-design-research/main/" + urllib.parse.quote(p)
    b = get_bin(raw)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(b)
    return p

with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
    list(ex.map(dl, wanted))
print("文档与索引下载完成 ->", os.getcwd())
PY
```

如果 GitHub Trees API 偶发限流，也可以直接从 Release `icon-library-20261226` 下载打包好的 **`handoff_docs_latest.zip`**（几 MB～30MB，内容与上面完全一致）：
`curl -L -o handoff_docs_latest.zip https://github.com/ODDSTEP/smartisan-icon-design-research/releases/download/icon-library-20261226/handoff_docs_latest.zip && unzip -q handoff_docs_latest.zip -d docs_pkg && cp -r docs_pkg/* .`

### 3.2 拉取图标（按包名/批次单张直下，或按分组整包 zip 下载）

**方式 ①：按需单张下载（最推荐，日常改图就用这个）**
用刚下载好的 `handoff_2026_12/tools/fetch_icons.py`（免 token、带 MD5 校验）：

```bash
# 下载 moboplayer 所有历史版本与最新版的 512 和 2048
python3 handoff_2026_12/tools/fetch_icons.py --pkg com.clov4r.android.nil --size both --out ./icons_mobo

# 只下终版11 的 IQ 工具箱 2048 母版
python3 handoff_2026_12/tools/fetch_icons.py --pkg org.zydz.tools --batch 终版11 --size 2048 --out ./iq_t11_2048

# 下载 IQ 在终版3 的全部版本（含深蓝 IQ 主力与齿轮备选）
python3 handoff_2026_12/tools/fetch_icons.py --pkg org.zydz.tools --batch 终版3 --size both --out ./iq_t3

# 下载官方原版与高清化的全部参考基准（皮皮喵）
python3 handoff_2026_12/tools/fetch_icons.py --app 皮皮喵 --category 官方 --size all --out ./pp_official
```

**方式 ②：整批打包下载（要整套对比时）**
Release **`icon-library-20261226`** 里放好了按内容分组的整包 zip（不分卷，每个均远小于 2GB）：
`https://github.com/ODDSTEP/smartisan-icon-design-research/releases/tag/icon-library-20261226`
具体每个 zip 装了什么，见下载下来的 `handoff_2026_12/05_大文件清单与下载说明.md`。

**方式 ③：自己按清单 curl**
读 `icons_library/INDEX/同款512与2048配对回溯表.csv` 或 `manifest.json`，里面每一款图标都直接给好了 **512 和 2048 的免 token 完整直链 URL**，复制即可下载。

---

## 4. 阅读顺序（严格按这个顺序读，少走一半弯路）

1. `handoff_2026_12/00_START_HERE_接手AI必读.md`（本文件：安全红线、方式 B 拉取方法、复述清单）
2. `handoff_2026_12/06_用户历史原话全集_按时间顺序_去噪.md`（**用户本人说过的所有原话**，按时间排序；后一条覆盖前一条冲突处）
3. `handoff_2026_12/07_标准演变与弯路复盘档案_含被废止标准原文与错因.md`（**本次专门补写的核心复盘**：V2 之后到现在的全部弯路、标准被替换原因、旧标准原文保留、10 个「理解偏用户意思」的真实案例、错因 6 分类）
4. `handoff_2026_12/02_硬规范与审美铁律_V3_含冲突裁定.md`（现行规范 V3 + 末尾 **V3.1 补充裁定**：废止 V2 D7 加底板兜底、拟物分寸 D4-1、去釉保护白本体、占比 0.96/0.995 口径）
5. `handoff_2026_12/03_图层拆解与镂空三分类_SOP.md`（图层、镂空、字腔、像素保真与 QA）
6. `handoff_2026_12/01_项目现状与终版12全解.md` + `04_逐枚图标拍板决策表.csv`（终版12 结构、每枚图标锁定形态与禁忌）
7. `icons_library/README_图标库总览与回溯指南.md` + `icons_library/INDEX/按包名回溯速查.md`（**怎么翻历代旧版本、哪些目录是错原图废稿不能碰、05/00/胖次改短等坑**）
8. 仓库根目录旧文档 `README.md` 与 `SMARTISAN_REDRAW_METHODOLOGY_V2.md`：**仅作历史背景阅读**（用户要求保留旧文），与 V3/V3.1 冲突处以 `07` 和 `02` 裁定为准。

---

## 5. 开工前「记忆唤醒测试」：先向用户复述以下 12 条约定再动手

按用户对前一位 AI 的要求，**开工前先复述关键约定**，用户确认你没理解偏再改：

1. **只改用户点名的**：没点名的图标、没点名的局部一律不动；不要把单次反馈泛化成全包规则（也不要从一个极端跳到另一个极端，如全加方底→全去方底）。
2. **先复述确认意图，先做 3～5 枚样张验证**：开工前用自己的话复述「改哪几枚、保留什么、参考图只借什么（形态还是材质）」，用户点头后先出少量样张，认可后再推全量。
3. **反油脂光/玉质感**：拒绝统一瓷釉、统一磨圆亮边、厚玻璃罩；高光由**物理身份**决定（FLAT / MATTE / LOCAL / ILLUS 四档），文字内容区扁平。
4. **拟物分寸（材质拟物、符号克制）**：载体物理纹理要真（配重块要有滚花/凹凸槽/铸铁颗粒，不能是平黑圆盘），但平面品牌符号拓扑与边缘不许为立体而分裂改形（如比特彗星）。
5. **背景形状跟着物理载体或核心图形走**：禁无理由圆角正方形/矩形底板；也不要乱加白底/灰底框（watt toolkit、大学搜题酱、隐秘参数教训）；废止「判断不了就加底板」的兜底。
6. **图层与镂空三分类**：Ⅰ 通孔透桌面（最终 alpha=0）；Ⅱ 层间镂空只挖本层、透下层颜色（最终 alpha 不挖穿，如字腔透纸色、mobo 竖缝透白盘）；Ⅲ 本体白/灰色块绝不抠、去釉也不压灰。
7. **字、小字、特殊标志不交给 AI 自由画**：汉字书法、`JT.CN`、mobo 双竖缝（左长缝+右下短缝）等从已验收层**确定性提取合成**；「按新材质重做」不等于让 AI 改造型（火星放大镜、深空发色教训）。
8. **特殊保护对象**：公示系统（`com.zongjucredit`）含国徽，禁止生成模型重画国徽（审核拦截+失真），原版国徽保真+底层材质合成；角色插画锁定原图发色五官。
9. **绝不做外投影/外灰晕**：提示词禁 + 只清实心蒙版之外的雾圈，绝不内缩抠本体白灰块；拟合外圆用上半部边缘避开灰影。
10. **版本与变体全留档、可回溯**：05 `org.ppsspp.ppsspp` 属于重绘对象放主重绘目录；02 备选保留原设计，修改则修改前后同夹；多版本对比按用户要求同夹放、文件名加版本后缀防覆盖；kiri 多款分独立子文件夹放 `org.tvp.kirikiroid2.png`。**任何旧版图标都能在 `icons_library/` 找到并下载（512 和 2048 都有）**，回溯时直接拉旧版母版，不靠记忆重画。
11. **死磕两次无效立即退回干净母版**：绝不在脏图上叠阈值/闭运算补丁；修改用「拆层→只改目标层→同源坐标合成（下层 0.5～1px 垫色 bleed）」。
12. **交付硬指标**：512×512px、单张 ≤512KB、RGBA、等比居中不拉伸（bbox 实际 fill 写清楚，0.96 或用户要的 0.995）；打包前闭环核对《拍板清单》防漏变体，单个 zip 不分卷，`zip.testzip()` 通过，附白底/黑底（建议加灰底）与 48px 混排总览图亲自过目后才发。

---

## 6. 用户发给新号 WorkBuddy 的标准开场白（方式 B）

> 请打开并阅读这个 GitHub 交接入口（公开仓库免 token）：
> `https://raw.githubusercontent.com/ODDSTEP/smartisan-icon-design-research/main/handoff_2026_12/00_START_HERE_接手AI必读.md`
> 我采用方式 B，不传本地 zip。请你严格按这份 00 文档第 3 节把最新交接文档、脚本、图标索引下载到你的工作区（不要全量 git clone 整个仓库），从 GitHub Release 按需下载你需要的 512/2048 图标包或用 `fetch_icons.py` 单张拉取。
> 读完后**先不要改任何图标**，先按 00 文档第 5 条向我复述关键约定（尤其是 07 复盘档案里的弯路与「理解偏意思」案例、图层镂空三分类、光泽四档与拟物分寸、05 和 02 的处理规则、终版12 的结构与怎么回溯旧版），我确认你理解对了再开工。
