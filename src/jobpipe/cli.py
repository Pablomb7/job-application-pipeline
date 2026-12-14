"""Command-line interface.

jobpipe rank   --profile profile.yaml --offers offers/
jobpipe letter --profile profile.yaml --offers offers/ --id <offer-id> [--out letters/]
jobpipe track  [--db applications.db] [--set <offer-id> <status>]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .generate import draft_letter
from .io import load_offers, load_profile
from .matching import rank, score
from .tracker import STATUSES, Tracker


def _cmd_rank(args: argparse.Namespace) -> int:
    profile = load_profile(args.profile)
    results = rank(load_offers(args.offers), profile)
    tracker = Tracker(args.db) if args.db else None
    print(f"{'score':>5}  {'verdict':<8}  {'company':<22}  title")
    for offer, match in results[: args.top]:
        print(f"{match.score:5.1f}  {match.verdict:<8}  {offer.company[:22]:<22}  {offer.title}")
        if args.explain:
            if match.missing_skills:
                print(f"{'':17}missing: {', '.join(match.missing_skills)}")
            for note in match.notes:
                print(f"{'':17}note: {note}")
        if tracker and match.score >= args.min_score:
            tracker.propose(offer.id, offer.company, offer.title, match.score)
    return 0


def _cmd_letter(args: argparse.Namespace) -> int:
    profile = load_profile(args.profile)
    offers = {o.id: o for o in load_offers(args.offers)}
    if args.id not in offers:
        print(f"Unknown offer id: {args.id}", file=sys.stderr)
        return 2
    offer = offers[args.id]
    text = draft_letter(offer, score(offer, profile), profile)
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        (out / f"{offer.id}.md").write_text(text, encoding="utf-8")
        print(f"Draft saved to {out / (offer.id + '.md')}. Review it before sending.")
    else:
        print(text)
    return 0


def _cmd_track(args: argparse.Namespace) -> int:
    tracker = Tracker(args.db)
    if args.set:
        tracker.set_status(args.set[0], args.set[1])
    for row in tracker.list():
        offer_id, company, title, sc, status = row
        print(f"{status:<10} {sc:5.1f}  {company:<22}  {title}  [{offer_id}]")
    print("summary:", tracker.summary())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jobpipe", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)

    p_rank = sub.add_parser("rank", help="score and rank offers against the profile")
    p_rank.add_argument("--profile", required=True)
    p_rank.add_argument("--offers", required=True)
    p_rank.add_argument("--top", type=int, default=20)
    p_rank.add_argument("--explain", action="store_true", help="show gaps and notes")
    p_rank.add_argument("--db", help="also add offers above --min-score to this tracker")
    p_rank.add_argument("--min-score", type=float, default=45)
    p_rank.set_defaults(func=_cmd_rank)

    p_letter = sub.add_parser("letter", help="draft a cover letter for one offer")
    p_letter.add_argument("--profile", required=True)
    p_letter.add_argument("--offers", required=True)
    p_letter.add_argument("--id", required=True)
    p_letter.add_argument("--out")
    p_letter.set_defaults(func=_cmd_letter)

    p_track = sub.add_parser("track", help="list applications and update their status")
    p_track.add_argument("--db", default="applications.db")
    p_track.add_argument("--set", nargs=2, metavar=("OFFER_ID", f"{{{','.join(STATUSES)}}}"))
    p_track.set_defaults(func=_cmd_track)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
