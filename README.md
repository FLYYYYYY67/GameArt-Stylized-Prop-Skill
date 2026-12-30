# GameArt Stylized Prop Skill

A Codex skill for retopologizing stylized game props and reviewing high-to-low mesh quality in Blender.

[简体中文](README_CN.md) · By 两条鱼

## What it does

- Plan a triangle budget around silhouette, visible structural details and actual viewing distance.
- Review openings, thin leaves and petals, curved frames, attachments and shading.
- Compare mesh candidates before replacing existing geometry; keep the source model and UVs intact.
- Audit original and evaluated triangle counts, boundary and loose edges, degenerate triangles and triangle aspect ratios with a read-only Blender script.

The skill is a workflow and inspection companion, not a one-click remesher. The audit does not certify UV overlap, surface fit, intersections or baking quality.

## Install

Copy the entire `stylized-prop-retopo` folder into your Codex skills directory (typically `~/.codex/skills/`), then invoke:

```text
$stylized-prop-retopo Review the current prop's high and low meshes. Identify where the triangle budget should be redistributed and how to verify the changes without modifying the source files.
```

The skill instructions are currently in Chinese. Blender is required to run the bundled audit; its path and triangle budget are configurable.

## Audit example

```bash
blender -b --factory-startup --disable-autoexec prop.blend --python-exit-code 1 -P stylized-prop-retopo/scripts/audit_prop.py -- --collection LOW --max-tris 3000
```

The script emits a single `PROP_AUDIT` JSON record. Save a baseline record (without the prefix) as UTF-8 JSON and add `--before baseline.json` to a later run to compare per-object triangle changes. Omit the collection argument for an isolated scene or the budget argument when no limit is specified.

Smoke-tested in Blender 4.4.0 on a synthetic cube and plane: 14 evaluated triangles, four open edges on the plane, and zero remaining budget at a limit of 14. This is a script smoke test, not an asset-quality benchmark.

## Contents

- [Skill instructions](stylized-prop-retopo/SKILL.md)
- [Read-only audit script](stylized-prop-retopo/scripts/audit_prop.py)

Related: [GameArt Retopo Skill](https://github.com/FLYYYYYY67/GameArt-Retopo-Skill), for broader game mesh and retopology workflows.
