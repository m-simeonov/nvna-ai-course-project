#!/usr/bin/env python3
"""Export Cursor agent transcripts into compact archives for course documentation.

Keeps only user and assistant text (no tool calls or tool results). Each archive is
gzip JSONL: a session_meta line, then one line per message with date, time and model.
A manifest.json with sizes and SHA-256 checksums is written next to the archives.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRANSCRIPTS = Path.home() / (
    ".cursor/projects/Users-martin-simeonov-projects-nvna-ai-course-project/agent-transcripts"
)
DEFAULT_OUTPUT = REPO_ROOT / "docs/ai_session_logs/archive"
DEFAULT_CONFIG = REPO_ROOT / "docs/ai_session_logs/export_config.json"

USER_QUERY_RE = re.compile(r"<user_query>\s*(.*?)\s*</user_query>", re.DOTALL)
TIMESTAMP_TAG_RE = re.compile(r"<timestamp>\s*(.*?)\s*</timestamp>", re.DOTALL)
TIMESTAMP_DISPLAY_RE = re.compile(
    r"^(?:\w+day,\s+)?(\w{3})\s+(\d{1,2}),\s+(\d{4}),\s+(\d{1,2}):(\d{2})\s+(AM|PM)\s+\(UTC([+-]\d{1,2})\)$"
)
MONTHS = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
}
# Assistant replies sometimes end with English narration after the visible Bulgarian answer.
THINKING_SPLIT_RE = re.compile(
    r"\n\n(?=(?:I'm |I am |Checking |Now I'm |The user )[\s\S]{20,})",
    re.MULTILINE,
)
DEFAULT_MODEL = "Auto (Cursor Agent)"


def _has_cyrillic(text: str) -> bool:
    return any("\u0400" <= ch <= "\u04ff" for ch in text)


def _extract_timestamp(raw: str) -> tuple[str | None, str | None]:
    """Return (ISO 8601 datetime, original display text) from a user message."""
    match = TIMESTAMP_TAG_RE.search(raw)
    if not match:
        return None, None
    display = match.group(1).strip()
    parsed = TIMESTAMP_DISPLAY_RE.match(display)
    if not parsed:
        return None, display
    month_s, day_s, year_s, hour_s, minute_s, ampm, tz_offset = parsed.groups()
    month = MONTHS.get(month_s)
    if month is None:
        return None, display
    hour = int(hour_s) % 12 + (12 if ampm == "PM" else 0)
    tz = timezone(timedelta(hours=int(tz_offset)))
    dt = datetime(int(year_s), month, int(day_s), hour, int(minute_s), tzinfo=tz)
    return dt.isoformat(), display


def _extract_user_text(raw: str) -> str | None:
    match = USER_QUERY_RE.search(raw)
    return match.group(1).strip() if match else None


def _trim_assistant_visible(text: str) -> str:
    text = text.strip()
    if not text:
        return ""
    parts = THINKING_SPLIT_RE.split(text, maxsplit=1)
    if len(parts) == 2 and _has_cyrillic(parts[0]):
        return parts[0].strip()
    if _has_cyrillic(text):
        return text
    # English-only narration chunks (tool commentary) are not part of the course log.
    return ""


def _message_text(message: dict) -> str:
    texts: list[str] = []
    for block in message.get("content") or []:
        if isinstance(block, dict) and block.get("type") == "text":
            text = block.get("text")
            if isinstance(text, str) and text.strip():
                texts.append(text)
    return "\n".join(texts)


def _normalize_record(obj: dict) -> dict | None:
    role = obj.get("role")
    if role not in ("user", "assistant"):
        return None
    message = obj.get("message")
    if not isinstance(message, dict):
        return None
    raw = _message_text(message)
    if not raw:
        return None

    if role == "user":
        text = _extract_user_text(raw)
        if not text:
            return None  # system injections without <user_query>
        record: dict = {"role": role, "text": text}
        at_iso, at_display = _extract_timestamp(raw)
        if at_iso:
            record["at"] = at_iso
        if at_display:
            record["at_display"] = at_display
        return record

    text = _trim_assistant_visible(raw)
    if not text:
        return None
    return {"role": role, "text": text}


def _collapse_turns(records: list[dict], session_model: str) -> list[dict]:
    """Merge consecutive assistant chunks; each assistant turn takes the time of its question."""
    collapsed: list[dict] = []
    assistant_buf: list[str] = []
    current_at: str | None = None
    current_at_display: str | None = None

    def flush_assistant() -> None:
        nonlocal assistant_buf
        if not assistant_buf:
            return
        combined = _trim_assistant_visible("\n\n".join(assistant_buf))
        if combined:
            turn: dict = {"role": "assistant", "text": combined, "model": session_model}
            if current_at:
                turn["at"] = current_at
            if current_at_display:
                turn["at_display"] = current_at_display
            collapsed.append(turn)
        assistant_buf = []

    for record in records:
        if record["role"] == "assistant":
            assistant_buf.append(record["text"])
            continue
        flush_assistant()
        current_at = record.get("at")
        current_at_display = record.get("at_display")
        collapsed.append(record)
    flush_assistant()
    return collapsed


def _load_export_config(path: Path) -> dict:
    if not path.is_file():
        return {"platform": "Cursor", "default_model": DEFAULT_MODEL, "sessions": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid export config (expected object): {path}")
    sessions = data.get("sessions")
    if sessions is None:
        data["sessions"] = {}
    elif not isinstance(sessions, dict):
        raise ValueError(f"export_config sessions must be an object: {path}")
    return data


def _default_model(config: dict, cli_default: str | None) -> str:
    if cli_default:
        return cli_default
    default = config.get("default_model")
    if isinstance(default, str) and default.strip():
        return default.strip()
    return DEFAULT_MODEL


def _session_model(session_id: str, config: dict, cli_default: str | None) -> str:
    entry = (config.get("sessions") or {}).get(session_id)
    if isinstance(entry, dict):
        model = entry.get("model")
        if isinstance(model, str) and model.strip():
            return model.strip()
    return _default_model(config, cli_default)


@dataclass
class SessionExport:
    session_id: str
    source_path: Path
    turn_count: int
    model: str
    source_bytes: int
    archive_bytes: int
    sha256: str


def _find_transcript_files(root: Path) -> list[Path]:
    if not root.is_dir():
        return []
    return sorted(root.glob("*/*.jsonl"))


def export_session(
    source: Path,
    dest_dir: Path,
    *,
    export_config: dict,
    cli_default_model: str | None,
    platform: str,
) -> SessionExport:
    session_id = source.parent.name
    dest_dir.mkdir(parents=True, exist_ok=True)
    archive_path = dest_dir / f"{session_id}.jsonl.gz"

    raw_records: list[dict] = []
    source_bytes = source.stat().st_size
    with source.open(encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(obj, dict):
                continue
            normalized = _normalize_record(obj)
            if normalized:
                raw_records.append(normalized)

    session_model = _session_model(session_id, export_config, cli_default_model)
    turns = _collapse_turns(raw_records, session_model)

    started_at = None
    started_at_display = None
    for record in turns:
        if record.get("role") == "user":
            started_at = record.get("at")
            started_at_display = record.get("at_display")
            break

    meta: dict = {
        "type": "session_meta",
        "session_id": session_id,
        "platform": platform,
        "model": session_model,
    }
    if started_at:
        meta["started_at"] = started_at
    if started_at_display:
        meta["started_at_display"] = started_at_display

    lines = [json.dumps(meta, ensure_ascii=False, separators=(",", ":"))]
    lines.extend(json.dumps(t, ensure_ascii=False, separators=(",", ":")) for t in turns)
    body = "\n".join(lines) + "\n"
    compressed = gzip.compress(body.encode("utf-8"), compresslevel=9)
    archive_path.write_bytes(compressed)

    return SessionExport(
        session_id=session_id,
        source_path=source,
        turn_count=len(turns),
        model=session_model,
        source_bytes=source_bytes,
        archive_bytes=len(compressed),
        sha256=hashlib.sha256(compressed).hexdigest(),
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--transcripts-dir",
        type=Path,
        default=DEFAULT_TRANSCRIPTS,
        help="Cursor agent-transcripts directory for this project",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Directory for .jsonl.gz archives and manifest",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=DEFAULT_CONFIG,
        help="Model names per session (Cursor does not store the model in transcripts)",
    )
    parser.add_argument(
        "--default-model",
        type=str,
        default=None,
        help="Override default_model from config for sessions without sessions.<id>.model",
    )
    args = parser.parse_args()

    export_config = _load_export_config(args.config)
    platform = export_config.get("platform")
    if not isinstance(platform, str) or not platform.strip():
        platform = "Cursor"
    platform = platform.strip()

    files = _find_transcript_files(args.transcripts_dir)
    if not files:
        print(f"No transcript .jsonl files under {args.transcripts_dir}", file=sys.stderr)
        return 1

    exports = [
        export_session(
            path,
            args.output_dir,
            export_config=export_config,
            cli_default_model=args.default_model,
            platform=platform,
        )
        for path in files
    ]

    total_source = sum(e.source_bytes for e in exports)
    total_archive = sum(e.archive_bytes for e in exports)
    ratio = (total_archive / total_source) if total_source else 0.0

    manifest = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "tool": "scripts/export_ai_session_logs.py",
        "export_config": str(args.config),
        "default_model": _default_model(export_config, args.default_model),
        "transcripts_dir": str(args.transcripts_dir),
        "session_count": len(exports),
        "total_source_bytes": total_source,
        "total_archive_bytes": total_archive,
        "compression_ratio": round(ratio, 4),
        "sessions": [
            {
                "session_id": e.session_id,
                "model": e.model,
                "source_file": str(e.source_path),
                "turn_count": e.turn_count,
                "source_bytes": e.source_bytes,
                "archive_file": f"{e.session_id}.jsonl.gz",
                "archive_bytes": e.archive_bytes,
                "sha256": e.sha256,
            }
            for e in exports
        ],
    }
    manifest_path = args.output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Exported {len(exports)} sessions to {args.output_dir}")
    print(f"Raw transcripts: {total_source:,} bytes -> archives: {total_archive:,} bytes ({ratio:.1%})")
    print(f"Manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
