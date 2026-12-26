# 00 · 接手 AI 必读（SmartisanOS 图标重绘项目 · 跨账号交接入口）

> **你是谁**：你是接手「锤子 SmartisanOS 风格图标重绘」项目的**新号 WorkBuddy**。你与前一位 AI **不在同一个账号、也不在同一个沙箱**，前一位 AI 沙箱里的 `/workspace` 文件**你看不到**。本项目所有公开可读的最新文档已放在 GitHub 仓库 `ODDSTEP/smartisan-icon-design-research`，大文件放在该仓库的 **GitHub Release**（公开直链，下载**不需要 token**）。

---

## 1. 一句话现状（先记住这句）

- 图标重绘已经完成了 **43 个基础应用 + 多风格备选**的十余轮迭代，最新交付给用户的是 **`Smartisan图标_终版12_新规范重绘_512px`**（包内 92 枚 512px 图标，含 35 个单版应用 + 05 PPSSPP 共 36 枚主目录图、7 组同夹对比图、kiri 5 款备选、02 的 18 款备选修改前后对照）。
- **当前停在「用户刚收到终版12，还没给出对终版12 的修改反馈」这一步**。你接手后用户很可能直接对终版12 提局部修改意见（例如「某图标再改一下」「哪一版保留」），也可能让你继续完善规范或打包。
- **因此你的最高纪律是**：用户点名的才改，没点名的**一个像素都不要动**；改之前先备份，按图层改后合成；绝不再用全局模板把一批图标重跑一遍。

---

## 2. 安全红线（务必逐字遵守）

1. 本仓库是 **公开仓库（Public）**。
2. **绝对禁止把 GitHub token 写进任何脚本、Markdown、git commit message、`.git/config` 的提交内容里**，更不能把含 token 的文本 commit 进公开仓库（GitHub 密钥扫描会在几秒内封禁 token，并可能带来安全风险）。
3. 本项目的旧 commit 里曾把 zip 分卷（`z01…z10`）直接 commit 进 git（所以仓库已有 300MB+）。**不要删旧提交（用户明确要求老内容保留）**，但你新增大文件时**一律传到 GitHub Release 附件（单附件上限 2GB，整包 zip 不用分卷）**，不要往 git 里塞几十 MB 以上的压缩包。
4. 本地交接包里**不含 GitHub token**。需要往 GitHub 写东西（push commit / 上传 Release）时，当场向用户索要 token，用环境变量或临时命令使用，用完不落盘进项目文件。

---

## 3. 第一步：把项目文档与大文件拉到你的工作区（全部免 token）

在你的 Linux 沙箱里执行（`curl -L` 跟随重定向，链接可直接复制）：

```bash
mkdir -p ~/smartisan_work && cd ~/smartisan_work

# ① 下载仓库最新文档与脚本（main 分支 zip，几 MB）
curl -L -o repo_main.zip https://github.com/ODDSTEP/smartisan-icon-design-research/archive/refs/heads/main.zip
unzip -q repo_main.zip
mv smartisan-icon-design-research-main repo
cd repo

# ② 下载 Release 大文件（全部免 token，整包 zip，不分卷）
BASE="https://github.com/ODDSTEP/smartisan-icon-design-research/releases/download/v12-handoff-20261226"

# 2.1 当前最新成品：终版12 全部 512px 图标（约 20MB，最优先下载！）
curl -L -o v12_redraw_512px.zip "$BASE/v12_redraw_512px.zip"

# 2.2 终版12 每一枚图标对应的 2048px 高清母版（目录与 512 包完全镜像；后续精修改图必须用这个，别拿 512 放大）
curl -L -o v12_master_2048px.zip "$BASE/v12_master_2048px.zip"

# 2.3 终版11 全量旧版母版（含 43 枚重绘 2048/512、官方原版干净素材、高清化 2048、胖次 4 备选子文件夹）
curl -L -o v11_legacy_full.zip "$BASE/v11_legacy_full.zip"

# 2.4 旧版全变体 512 汇总（A 级 49 枚 + B 级 18 枚旧版原图、原版/高清化对照、台账 CSV）
curl -L -o legacy_full_summary_512.zip "$BASE/legacy_full_summary_512.zip"

# 2.5 历史独有重绘 2048 母版补遗（终版11 里没有的早期不同造型，已去重）
curl -L -o legacy_extra_masters_2048.zip "$BASE/legacy_extra_masters_2048.zip"
```

下载完成后解压到独立目录（避免同名覆盖），例如：

```bash
mkdir -p ~/smartisan_work/assets
cd ~/smartisan_work/assets
for f in v12_redraw_512px v12_master_2048px v11_legacy_full legacy_full_summary_512 legacy_extra_masters_2048; do
  mkdir -p "$f" && unzip -q "../$f.zip" -d "$f"
done
```

如担心下载不完整，可用仓库 `handoff_2026_12/SHA256SUMS.txt` 里的哈希校验：`sha256sum -c handoff_2026_12/SHA256SUMS.txt`。

> 另外，用户发给你的**本地交接包 zip**（如果你是在 WorkBuddy 里收到用户上传的这个 zip）里面已经直接内置了：
> - 本目录全部 Markdown / CSV 文档、`tools/` 工具脚本、`ref_images/` 用户参考原图、`previews/` 预览图；
> - **`v12_redraw_512px.zip`（终版12 全部 92 枚 512 图标）**。也就是说你先解压本地交接包，就能立刻看到当前最新成品，不必等几百 MB 的大包下完再干活。

---

## 4. 阅读顺序（按这个顺序读，少走弯路）

1. `00_START_HERE_接手AI必读.md`（本文件：安全规则、下载方式、复述清单）
2. `06_用户历史原话全集_按时间顺序_去噪.md`（**用户本人说过的所有原话**，按时间排序；后一条覆盖前一条冲突处）
3. `02_硬规范与审美铁律_V3_含冲突裁定.md`（现行设计规范 + **与旧 README/V2 冲突处的裁定**，防止你被旧文档误导）
4. `03_图层拆解与镂空三分类_SOP.md`（用户最看重的图层、镂空、字腔、像素保真与 QA 方法）
5. `01_项目现状与终版12全解.md`（终版12 包内每个目录是什么、哪枚是怎么做出来的、已知可优化点）
6. `04_逐枚图标拍板决策表.csv`（按包名查每个图标锁定的形态、材质、禁忌、用户原话依据）
7. 仓库根目录旧文档 `README.md` 与 `SMARTISAN_REDRAW_METHODOLOGY_V2.md`：**作为历史背景阅读**，其中与 V3 冲突的部分**一律以 V3 为准**（冲突对照见 `02` 文档第 5 节）。

---

## 5. 开工前「记忆唤醒测试」：先向用户复述以下 10 条约定再动手

按用户对前一位 AI 的要求，**开工前先复述关键约定**，用户确认你没理解偏再改：

1. **只改用户点名的**：没点名的图标、没点名的局部一律不动；不要把局部经验泛化成全包规则。
2. **反油脂光/玉质感**：拒绝统一瓷釉、统一磨圆亮边、厚玻璃罩、玉石反光；高光必须由**物理身份**决定（光泽四档 FLAT / MATTE / LOCAL / ILLUS），文字内容区扁平。
3. **禁止无脑圆角正方形/圆角矩形底板**：背景轮廓优先由核心图形轮廓等比同心外扩或取真实物理载体（电影票根、购物袋、报纸、工具箱、哑铃配重块、PCB 主板、斜平行四边形等）。
4. **图层与镂空三分类**：通孔透桌面（alpha=0）；**层间镂空只挖本层、透出下层颜色（最终 alpha 不挖穿）**；本体白/灰色块绝不抠掉（白胡须、猫耳内、白 K、白 P 等）。
5. **字与标志结构不交给 AI 自由发挥**：汉字书法字标、`JT.CN`、`chinanews.com`、moboplayer 双竖缝三角等，优先从已验收图层**确定性提取/合成**，防 AI 写错字、丢竖缝。
6. **绝不做外投影/外灰晕**：提示词禁用 + 出图后只清外轮廓之外的雾圈，绝不内缩腐蚀本体内部白灰块；早期用户痛恨「下方右方一圈白阴影」和「抠掉本体灰白块」两件事。
7. **特殊保护对象**：公示系统（`com.zongjucredit`）含国徽，AI 生图会被内容审核拦截且画不准国徽细节——只能原版国徽保真超分 + 底层材质合成；角色插画锁定原图发色五官，不被 AI 换发色换物种。
8. **变体一个不能漏，命名规范防覆盖**：一个应用多风格/多版本时，按用户当前指定的目录规则存放；放同一文件夹对比时文件名加版本后缀避免覆盖；单版本规范名为 `包名.png`。当前打包**不含原版组（03）与高清化组（04）**，但 **05 `org.ppsspp.ppsspp` 属于重绘对象**。
9. **死磕两次无效立即退回干净母版**：绝不在脏图上叠阈值/闭运算补丁；修改用「拆层→只改目标层→同源坐标合成」。
10. **交付硬指标**：512×512px、单张 ≤512KB、RGBA、按用户要求单个 zip 不分卷（本地交接包 ≤100MB），打包后断言变体数量齐全、两两不意外重复、`zip.testzip()` 通过，并附白底/黑底总览图亲自过目。

---

## 6. 建议的开场白（用户可以直接复制发给新号 WorkBuddy）

> 我这边有一份交接包（zip）发你。请你先解压它，并严格按照里面 `00_START_HERE_接手AI必读.md` 的指引，从 GitHub Release 下载需要的大文件包（链接都免 token），读完用户原话全集、V3 硬规范和逐枚决策表。然后先不要改图标，先把你的理解（尤其是图层镂空三分类、光泽四档、没让动的不动、05 和 02 的处理规则、当前终版12 的结构）复述给我听，我确认你理解对了再开工。
