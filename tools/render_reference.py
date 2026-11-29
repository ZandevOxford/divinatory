"""Rearrange the markdown Sphinx builds into ``docs/reference``.

`make markdown` in `docs/` writes what the HTML build writes: a landing page at
`index.md` and the module pages under `api/`. This turns that into what GitHub
serves beside the other generated documents:

* **Sphinx's `index.md` is dropped.** It restates the README, and it is the
  only page linking to `genindex`, `py-modindex` and `search`, which the
  markdown builder does not generate.
* **`api/index.md` becomes `reference.md`**, beside the `reference/` directory
  rather than inside it, so `docs/` lists the section as one page. Only its
  links to the module pages are rewritten, since only it moved relative to them.
* **The module pages go into `reference/`** together, so their links to each
  other are unchanged.

`make -C docs documents` runs this after the markdown build.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

#: The section's name: `reference.md` and `reference/` on disk.
SECTION = "reference"

#: Where the module pages sit in the Sphinx output, from `docs/sphinx/api/`.
SOURCE_SUBDIR = "api"

#: A relative link to a sibling module page, as the promoted landing page holds
#: it: `](engine.md)` or `](draws.md#module-mcp_divination.draws)`. Anchored on
#: `](` so it cannot match prose, and excluding a scheme so the absolute links
#: to docs.python.org are left alone.
SIBLING_LINK = re.compile(r"\]\((?!\w+:)([a-z_]+)\.md")


def rearrange(build: Path, dest: Path) -> int:
    """Write `dest/reference.md` and `dest/reference/` from a markdown build.

    Whatever was at either path is removed first: this is generated output, and
    a page left behind by a renamed module would otherwise still look exactly
    as correct as the rest.
    """
    pages = sorted((build / SOURCE_SUBDIR).glob("*.md"))
    landing = build / SOURCE_SUBDIR / "index.md"
    if not landing.is_file():
        print(f"no landing page at {landing}", file=sys.stderr)
        return 1
    module_pages = [page for page in pages if page != landing]
    if not module_pages:
        print(f"no module pages in {build / SOURCE_SUBDIR}", file=sys.stderr)
        return 1

    section_dir, section_file = dest / SECTION, dest / f"{SECTION}.md"
    for stale in (section_dir, section_file):
        if stale.is_dir():
            shutil.rmtree(stale)
        elif stale.exists():
            stale.unlink()
    section_dir.mkdir(parents=True)

    section_file.write_text(SIBLING_LINK.sub(rf"]({SECTION}/\1.md", landing.read_text()))
    for page in module_pages:
        shutil.copy(page, section_dir / page.name)
    print(f"{section_file} from {landing.name}, {len(module_pages)} pages in {section_dir}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("build", type=Path, help="the markdown build, e.g. docs/_build/markdown")
    parser.add_argument("dest", type=Path, help="the directory to write the section into")
    args = parser.parse_args(argv)

    for directory in (args.build, args.dest):
        if not directory.is_dir():
            print(f"not a directory: {directory}", file=sys.stderr)
            return 1
    return rearrange(args.build, args.dest)


if __name__ == "__main__":
    raise SystemExit(main())
