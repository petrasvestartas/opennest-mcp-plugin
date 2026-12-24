# OpenNest

Nest parts on sheets with little waste, for laser, water jet and CNC cutting. A drawing (DXF, SVG) or a list of sizes goes in, a checked
cutting layout and a picture come out.

![Parts on one sheet, small parts inside the frames](https://raw.githubusercontent.com/petrasvestartas/OpenNest/main/docs/assets/mcp/shapes.png)

## Before you start

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.12, 3.13 or 3.14. The first start downloads about 330 MB from PyPI, so give it more time once:

```sh
MCP_TIMEOUT=600000 claude
```

In PowerShell: `$env:MCP_TIMEOUT=600000; claude`. Later starts take a few seconds.

Windows and Linux with Intel or AMD processors, Mac with both kinds. Not on Windows or Linux with ARM processors.

## Try it

Sample drawing with 35 parts: [parts.svg](https://petrasvestartas.github.io/OpenNest/assets/mcp/drawing/parts.svg). Save it, then give its full path:

1. "What is in /path/to/parts.svg? Are all outlines closed?"
2. "Nest the parts of /path/to/parts.svg on sheets of 1000 x 1000 mm, 3 mm apart, and write nest.dxf beside it."
3. "Place 10 rectangles of 200 x 100 mm and 8 discs of 60 mm on a sheet of 1000 x 500 mm, 2 mm apart, and compare the solvers."

## Tools

| Tool | What it does | Writes files |
|---|---|---|
| `inspect_parts` | Lists parts, holes, unit and broken outlines of a drawing | no |
| `nest` | Places the parts, checks the result, returns a picture | only if asked |
| `compare_solvers` | Runs the same job with every solver | no |
| `pack_rows` | Lays parts out in rows, without nesting | only if asked |
| `validate_layout` | Checks a layout for overlaps, spacing, margin and rotation limits | no |

A skill, `nesting`, tells the assistant how to use them.

## What runs on your computer

`uv` starts `server.py`, which runs the package [opennest-mcp](https://pypi.org/project/opennest-mcp/). `uv.lock` pins it and everything it needs, with checksums. `uv` downloads these packages from PyPI at the first start and after an update of the plugin. It starts one more local process for the solver. Existing files are replaced only when asked.

## Privacy

The server works on your computer, sends nothing and collects nothing. The assistant sees the results of the tools.
[Privacy](https://petrasvestartas.github.io/OpenNest/mcp_privacy/)

## Problems

**The tools are missing:** the first download took longer than the program waited (30 seconds). Open `/mcp`, choose `opennest` and
reconnect. On a slow line this can fail again and again, because a large package that was cut off starts from zero: start once with the line
above, it waits ten minutes.

Other questions: [guide](https://petrasvestartas.github.io/OpenNest/mcp/) and [issues](https://github.com/petrasvestartas/OpenNest/issues).

MIT License.
