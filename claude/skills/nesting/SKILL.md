---
name: nesting
description: Nest parts on sheets with the OpenNest tools. Use when the user wants to place, nest or pack parts on sheets for laser, plasma or water jet cutting, CNC routing, fabric, leather, foam or paper, save material, or check a cutting layout, from a DXF, SVG or .pb file or from a list of sizes.
---

# Nesting with OpenNest

1. **Full paths.** The server does not run in the folder of the user: give full paths for drawings and results.
2. **Know the job.** You need the parts, the sheet size and number, and the distance between parts. Ask for what is missing in one
   question. Suggest a spacing: laser 1 to 3, router tool diameter plus 1 to 2 (mm). Ask about grain or a good side for wood, fabric
   and brushed metal: `turn` parts drawn the other way by 90 degrees and set `rotations` 2. Parts are never mirrored.
3. **Look at the file first.** Call `inspect_parts`. Say how many parts, which unit, and what is broken. A part 25.4 times too large or
   small means a wrong unit: set `file_options.units`. Never use `skip_broken` without asking.
4. **Nest.** `solver: auto`, `time_limit` 20 for a first look. For the final layout use 60 to 300 seconds. One file part needed several
   times: `file_options.part_settings`.
5. **Read the result.** Look at the picture, `not_placed` and `check`. If `check.ok` is false, do not hand the layout over: use `nfp` or
   more time. If parts are left out, tell the user the reason given.
6. **Save material.** A nearly empty last sheet is worth another try: more time, `compare_solvers`, a smaller margin, free rotations, or
   fewer copies. Say what you changed and what it brought.
7. **Save cutting time.** Laser, straight parts, exact size not critical: offer `cut_shared_once` with `spacing` 0, `rotations` 4 and solver
   `nfp`. Say first that the kerf cannot be compensated on shared edges and that loose parts can move. Report length and starts saved.
8. **Labels.** Many similar parts, or parts that somebody has to sort: offer `labels` `names` or `numbers`. They are engraved, not cut.
9. **Hand over.** Write `.dxf` for the machine and `.json` to check or repeat it, next to the input and under new names. Overwrite only
   after the user has agreed. Report sheets, use in percent, parts left out, and the check.

Solvers: `nfp` for most jobs, touching parts and a fixed order (`input_order`); `collision` for curved parts and any angle;
`constructive` (OpenNestConstructive) for a few fixed angles and a fixed order. More in the resource `opennest://guide`.
If the tools are missing, the server did not start. Tell the user what to check; install nothing yourself:

- [uv](https://docs.astral.sh/uv/) and Python 3.12, 3.13 or 3.14 are needed.
- The first start downloads about 330 MB of solvers and can take longer than the 30 seconds the program waits. Reconnect `opennest` in `/mcp`.
  If that fails again, the line is slow: start the program once with the environment variable `MCP_TIMEOUT=600000`.
