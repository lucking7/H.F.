# 墨线手绘图标复核

本轮采用审核页确认的 14 张重绘，比较基线为 `79984ef` 中的 128px 图标。每组左侧为基线，右侧为重绘。上排以 128px 展示，下排以 16px、24px 和 32px 展示。

![十四枚墨线图标重绘前后的同尺寸对照](review-comparison.png)

## 重绘要点

- Proxy 将斜穿圆环改为横穿新月门，和男性符号的剪影拉开距离。Fallback 用受阻的上路和下绕箭头表达备用路径。
- Speed 采用黑白切面的闪电，和 Smart 的菱星罗盘区分。Protection 将实墨收拢在星徽内侧，保留盾缘和中央留白。
- Download 和 Upload 用一对方向相反的箭头与同形托掌。24px 以上更容易读出箭头方向，16px 的箭尖和掌部细节仍小。其他图标上的装饰星和散点在 16px 下也会简化成小点。

## 原图溯源

`astrology`、`astronomy`、`brightstar1`、`brightstar2`、`magic`、`magicsun`、`star` 和 `stars` 最早见于 H.F. 的同一次提交。`crystal` 和 `magiccard` 在较晚的提交中进入仓库。[首批八枚](https://github.com/lucking7/H.F./commit/f466e308e976148d8d037890603758a950594701) · [另两枚](https://github.com/lucking7/H.F./commit/3ab816b5bb267a5f21765faee07d78e9f5882e60)

旧 PNG 的 Photoshop 元数据记录了编辑及导出过程。原画作者、作品页和原始授权仍未确认。旧图以原文件保留，新稿的矢量图形由本仓库脚本生成。Koboyo 样本用于审核比较，发布素材仅采用本仓库的绘制产物及上述既有 PNG。[SVG 绘制脚本](scripts/build.py)
