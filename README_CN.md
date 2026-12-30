# GameArt 风格化道具 Skill

用于风格化游戏道具重拓扑、面数分配和 Blender 高低模质量复查的 Codex Skill。

[English](README.md) · 作者：两条鱼

## 功能

- 按观察距离、剪影和结构分配三角面预算，而非统一减面。
- 检查镂空、弧形框架、薄片、安装接触和法线阴影。
- 在独立副本中对比方案，保留原模型与 UV，优先解决局部结构问题。
- 使用只读脚本统计原始网格与修改器求值后的面数、开放边、松散边、退化三角面与狭长三角面，并对比两版面数变化。

它不是一键自动重拓扑插件；审计脚本也不能替代 UV 重叠、几何相交、贴合和烘焙质量检查。

## 安装及使用

将整个 `stylized-prop-retopo` 文件夹复制到 Codex 的 skills 目录（通常为 `~/.codex/skills/`）。

```text
$stylized-prop-retopo 检查当前道具的高低模，找出最值得重新分配面数的部位，给出验证方案，不修改原工程。
```

运行网格审计需安装 Blender，并按当前项目指定文件、集合和面数上限。例如：

```bash
blender -b --factory-startup --disable-autoexec prop.blend --python-exit-code 1 -P stylized-prop-retopo/scripts/audit_prop.py -- --collection LOW --max-tris 3000
```

将输出中去掉 `PROP_AUDIT` 前缀的 JSON 记录保存为 UTF-8 文件，下一版加上 `--before baseline.json` 即可比较各对象的面数变化。当整个场景已隔离为低模时可省略集合参数；没有明确预算时可省略上限。

已在 Blender 4.4.0 使用合成方块和平面执行冒烟测试：合计 14 三角面，平面 4 条开放边，上限为 14 时余额为 0。这是脚本基础功能验证，并非实际资产质量测试。

## 文件

- [Skill 主文件](stylized-prop-retopo/SKILL.md)
- [网格审计脚本](stylized-prop-retopo/scripts/audit_prop.py)

相关项目：[GameArt Retopo Skill](https://github.com/FLYYYYYY67/GameArt-Retopo-Skill)。
