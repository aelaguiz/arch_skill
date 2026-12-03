"""`decision_deck.py reference [section]`: the full reference, printed one section at a time.

`decision_deck.py --help` prints SHORT: what the tool is and where each part of the reference lives. The reference
itself is long, and an agent that reads all of it carries it in its context for every later turn, so it prints only
the section a step needs: `subcommands` (what each subcommand does), `spec` (every spec key and evidence kind),
`ledger` (the ledger records) or `server` (the routes, the files beside the ledger and the layout rule); no section
prints it all. The text is decision_deck_help.HELP, unchanged, cut at its own headings.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from decision_deck_help import HELP  # noqa: E402

HEADS = {"subcommands": "Subcommands:", "spec": "Spec (JSON;", "ledger": "Ledger records (", "server": "Routes:"}

SHORT = HELP[:HELP.index(HEADS["subcommands"])].rstrip() + """

The reference is long, so it prints one section at a time; read only the one the step needs:
  decision_deck.py reference spec          every spec key and evidence kind (writing or fixing a spec)
  decision_deck.py reference subcommands   what each subcommand does and prints
  decision_deck.py reference ledger        the ledger records
  decision_deck.py reference server        the routes, the files beside the ledger and the layout rule
  decision_deck.py reference               all of it
Each subcommand's own --help gives its flags. How an agent runs a round: the skill's SKILL.md."""


def section(name: str | None) -> str:
    """The reference text for `name` (one of HEADS), or all of it for None."""
    if not name:
        return HELP
    start = HELP.index(HEADS[name])
    later = [HELP.index(h) for h in HEADS.values() if HELP.index(h) > start]
    return HELP[start:min(later) if later else len(HELP)].rstrip()


def cmd_reference(args) -> int:
    print(section(args.section))
    return 0


def add(sub) -> None:
    """Register `reference` on decision_deck.py's subparsers."""
    r = sub.add_parser("reference", help="print the reference, one section at a time (spec, subcommands, ledger, "
                                         "server)", description=__doc__.split("\n\n")[0])
    r.add_argument("section", nargs="?", choices=sorted(HEADS), help="the section to print (default: all)")
    r.set_defaults(func=cmd_reference)
