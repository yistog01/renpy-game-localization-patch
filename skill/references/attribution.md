# 署名与许可（按需加载）

允许执行本 Skill 的一方可在补丁完成后询问是否需要署名；仅当对方需要时加载并使用本部分，可询问：

> 补丁制作完成，是否需要署名？

署名规则默认只询问创作者署名：需要时按下面的默认逻辑与模板添加创作者署名与字体许可信息，不需要时按常规输出。字体许可文本按其原许可要求随字体保留（如 OFL 字体的许可全文）。

## 1. 公开发布补丁的默认署名逻辑

默认采用面向玩家的呈现：在游戏「关于 / 致谢」页显示创作者署名、字体来源与许可信息，并在补丁内与补丁旁各附一份同文的许可说明文件。署名仅使用创作者提供的名称；署名名称、措辞、位置与语言可按创作者要求调整。

1. **作者行**：「中文本地化补丁由 <作者> 制作。」
   - 原版 about / credits 已有原作者或制作组署名：放在原作者署名之后，另起一行。
   - 原版 about 没有作者名：放在新增声明块的首行。
2. **字体来源与许可行**：放在原版 Ren'Py 许可行（`[renpy.license!t]`）下方。列出本补丁包含的字体、来源或派生关系（如实例化、调整纵向度量）、许可名称（如 SIL Open Font License 1.1）与许可文本在补丁内的位置；公开补丁默认只列允许再分发的字体，并注明可依许可分发。
3. **试用字体的例外说明（默认模板）**：若补丁含不可再分发的字体（例如个人试作用的系统商业字体），在许可行后补一行：
   「本补丁为个人试作品，不可公开发布；补丁内 <字体>（<版权方>）不包含于上述开源许可，未获得再分发许可，不可分发、传播或用作商业用途。」
   公开发布时默认替换为可再分发字体，并去掉这一行。
4. **位置**：`screen about()` 滚动区底部，原版 `Made with Ren'Py ... [renpy.license!t]` 行之后，先 `null height 24`，再按顺序放上述文本（样式 `about_text`）。原版权行、致谢条目与其它控件保持原样。
5. **语言呈现**：通过 `_("...")` 写入 `translate <LANG> strings:` 的 `old` / `new`，英文模式显示英文、中文模式显示中文，各自使用对应字体。

## 2. 默认模板

### 2.1 关于页声明

在 `screen about()` 的 `Made with Ren'Py ...` 文本之后加入：

```renpy
            null height 24
            text _("Chinese localization patch by <Author>.") style "about_text"
            text _("Open-source font licenses: UI text uses <FontA> (<source/derivation>); body text uses <FontB> (<source/derivation>). Both are licensed under the <License> (license texts bundled in this patch at <path>); redistribution is permitted under that license.") style "about_text"
```

对应的字符串表（英文在 `old`、中文在 `new`）：

```renpy
translate chinese strings:
    old "Chinese localization patch by <Author>."
    new "中文本地化补丁由 <作者> 制作。"
    old "Open-source font licenses: UI text uses <FontA> (<source/derivation>); body text uses <FontB> (<source/derivation>). Both are licensed under the <License> (license texts bundled in this patch at <path>); redistribution is permitted under that license."
    new "开源许可字体：界面使用 <字体A>（<来源/派生>），正文使用 <字体B>（<来源/派生>），均遵循 <许可>（许可全文见补丁内 <路径>），可依许可分发。"
```

若含本机试作用的商业字体，在上述两行之后追加一行声明（中英各一条字符串）：

```renpy
            text _("This patch is a personal test build and must not be publicly released. The <usage> font <FontC> (<copyright holder>) is not covered by the above open-source license and is included without a redistribution license; distribution, transmission or commercial use is strictly prohibited.") style "about_text"
```

```renpy
    old "This patch is a personal test build and must not be publicly released. The <usage> font <FontC> (<copyright holder>) is not covered by the above open-source license and is included without a redistribution license; distribution, transmission or commercial use is strictly prohibited."
    new "本补丁为个人试作品，不可公开发布；补丁内 <用途> 字体 <字体C>（<版权方>）不包含于上述开源许可，未获得再分发许可，不可分发、传播或用作商业用途。"
```

### 2.2 补丁内与补丁旁的声明文件（默认）

默认在补丁内放 `tl/<LANG>/PATCH_NOTICE.txt`，并在补丁旁放一份同名说明文件（如 `补丁声明.txt`），内容与关于页一致，例如：

```
【字体许可声明】
中文本地化补丁由 <作者> 制作。

本补丁使用的字体与许可：
- 界面：<字体A>（<来源/派生>），<许可>；
- 正文：<字体B>（<来源/派生>），<许可>。

许可全文见补丁内 <路径>。以上字体可依许可分发；本补丁不包含原版游戏字体及原版商业素材。
```

## 3. 许可信息与来源（按需默认信息）

- **字体许可文本**：随补丁附带原字体的许可全文（如 `tl/<LANG>/fonts/OFL-*.txt`），字体文件内的版权与许可条目保持原样。
- **派生或修改过的开源字体**：按原许可保留版权与许可声明；若原许可包含保留字体名（Reserved Font Name）条款，修改版默认采用新的文件名与内部 family / full / PostScript 名，并在来源说明中注明派生关系。
- **本机商业字体**：交付说明默认标注「仅限本机试作、不可公开分发」；正式发布时替换为可再分发字体并更新上述声明。
