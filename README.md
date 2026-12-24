# OpenNest plugins

Nest parts on sheets from AI assistants. One folder for each store:

| Folder | Store |
|---|---|
| [`claude/`](claude) | Claude directory |
| [`antigravity/`](antigravity) | Antigravity Marketplace |

Both start [opennest-mcp](https://pypi.org/project/opennest-mcp/) from [OpenNest](https://github.com/petrasvestartas/OpenNest). MIT License.

The pins follow new releases by themselves: [`update.yml`](.github/workflows/update.yml) looks every day, tries the new versions on Windows, Mac
and Linux, and commits them only if everything works. By hand: `python tools/update.py`.
