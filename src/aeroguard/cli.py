"""Command-line interface for reproducible AEROGUARD demos and queries."""

from __future__ import annotations

import argparse
import json
import sys

from aeroguard.agent import SecurityAnalyst
from aeroguard.config import settings
from aeroguard.demo_data import SESSION_ID
from aeroguard.langchain_agent import LangChainUnavailable, ask_with_langchain
from aeroguard.service import run_demo
from aeroguard.storage import Storage


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aeroguard", description="Drone Security Analyst prototype")
    sub = parser.add_subparsers(dest="command", required=True)
    demo_parser = sub.add_parser("demo", help="ingest the built-in sample surveillance session")
    demo_parser.add_argument("--keep-existing", action="store_true", help="do not clear the sample session first")
    ask_parser = sub.add_parser("ask", help="ask a follow-up question over indexed evidence")
    ask_parser.add_argument("question", help="natural-language question")
    ask_parser.add_argument("--session", default=SESSION_ID)
    ask_parser.add_argument("--langchain", action="store_true", help="use optional LangChain tool-calling agent")
    search_parser = sub.add_parser("search", help="search indexed frames")
    search_parser.add_argument("--query", default="")
    search_parser.add_argument("--zone")
    search_parser.add_argument("--object-type")
    search_parser.add_argument("--session", default=SESSION_ID)
    summary_parser = sub.add_parser("summary", help="print the session summary")
    summary_parser.add_argument("--session", default=SESSION_ID)
    alerts_parser = sub.add_parser("alerts", help="list security and safety alerts")
    alerts_parser.add_argument("--session", default=SESSION_ID)
    args = parser.parse_args(argv)

    if args.command == "demo":
        pipeline, results = run_demo(reset=not args.keep_existing)
        summary = pipeline.context.summarize(SESSION_ID)
        print(json.dumps({
            "session_id": SESSION_ID,
            "processed_frames": len(results),
            "new_alerts": sum(len(result.alerts) for result in results),
            "summary": summary.model_dump(),
        }, indent=2, default=str))
        return 0

    storage = Storage(settings.database_path)
    if args.command == "ask":
        if args.langchain or settings.langchain_enabled:
            try:
                print(ask_with_langchain(storage, args.session, args.question))
                return 0
            except LangChainUnavailable as exc:
                print(f"LangChain is unavailable: {exc}\nUsing deterministic analyst fallback.", file=sys.stderr)
        print(SecurityAnalyst(storage).answer(args.session, args.question))
        return 0
    if args.command == "search":
        rows = storage.search_frames(
            query=args.query or None, zone=args.zone, object_type=args.object_type,
            session_id=args.session, limit=500,
        )
        print(json.dumps(rows, indent=2, ensure_ascii=False, default=str))
        return 0
    if args.command == "summary":
        from aeroguard.context import ContextManager
        print(json.dumps(ContextManager(storage).summarize(args.session).model_dump(), indent=2, default=str))
        return 0
    if args.command == "alerts":
        print(json.dumps(storage.list_alerts(args.session), indent=2, ensure_ascii=False, default=str))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
