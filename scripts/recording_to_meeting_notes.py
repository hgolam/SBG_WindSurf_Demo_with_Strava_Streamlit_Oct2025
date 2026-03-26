#!/usr/bin/env python3
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


DEFAULT_HEADERS = [
    "Summary",
    "Key Points",
    "Disagreements",
    "Agreements",
    "Next Steps",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Transcribe a recording with speaker labels and generate meeting notes."
    )
    parser.add_argument("audio", help="Path to audio/video file")
    parser.add_argument(
        "--headers",
        default=",".join(DEFAULT_HEADERS),
        help="Comma-separated note headers",
    )
    parser.add_argument(
        "--out-root",
        default="output/transcribe",
        help="Root output directory (default: output/transcribe)",
    )
    parser.add_argument(
        "--job-id",
        default="",
        help="Optional job ID (default: auto timestamped)",
    )
    parser.add_argument("--language", default="", help="Optional language hint, e.g. en")
    parser.add_argument(
        "--known-speaker",
        action="append",
        default=[],
        help='Known speaker reference as NAME=PATH (repeatable, max 4)',
    )
    parser.add_argument(
        "--summary-model",
        default="gpt-4.1-mini",
        help="Model to generate meeting notes",
    )
    return parser.parse_args()


def resolve_transcribe_cli() -> str:
    codex_home = os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))
    cli_path = os.environ.get(
        "TRANSCRIBE_CLI",
        str(Path(codex_home) / "skills" / "transcribe" / "scripts" / "transcribe_diarize.py"),
    )
    if not Path(cli_path).exists():
        raise FileNotFoundError(f"Transcribe CLI not found: {cli_path}")
    return cli_path


def ensure_openai_key() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set in this shell.")


def build_job_dir(out_root: Path, audio_path: Path, job_id: str) -> Path:
    if job_id:
        use_id = job_id
    else:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        use_id = f"{audio_path.stem}_{stamp}".replace(" ", "_")
    out_dir = out_root / use_id
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def run_transcription(
    cli_path: str,
    audio_path: Path,
    out_dir: Path,
    language: str,
    known_speakers: list[str],
) -> Path:
    cmd = [
        sys.executable,
        cli_path,
        str(audio_path),
        "--model",
        "gpt-4o-transcribe-diarize",
        "--response-format",
        "diarized_json",
        "--chunking-strategy",
        "auto",
        "--out-dir",
        str(out_dir),
    ]
    if language:
        cmd.extend(["--language", language])
    for speaker in known_speakers:
        cmd.extend(["--known-speaker", speaker])

    subprocess.run(cmd, check=True)
    transcript_path = out_dir / f"{audio_path.stem}.transcript.json"
    if not transcript_path.exists():
        raise FileNotFoundError(f"Expected transcript output missing: {transcript_path}")
    return transcript_path


def build_transcript_text(payload: Any) -> str:
    if isinstance(payload, dict):
        if isinstance(payload.get("text"), str) and payload["text"].strip():
            return payload["text"].strip()

        segments = payload.get("segments")
        if isinstance(segments, list):
            lines: list[str] = []
            for item in segments:
                if not isinstance(item, dict):
                    continue
                text = str(item.get("text", "")).strip()
                if not text:
                    continue
                speaker = str(item.get("speaker", "Speaker")).strip() or "Speaker"
                lines.append(f"[{speaker}] {text}")
            if lines:
                return "\n".join(lines)

    return json.dumps(payload, ensure_ascii=True, indent=2)


def generate_notes_markdown(
    transcript_text: str,
    transcript_json: Any,
    headers: list[str],
    model: str,
) -> str:
    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError("openai SDK not installed. Install with `uv pip install openai`.") from exc

    header_list = "\n".join([f"- {h}" for h in headers])
    instructions = (
        "Create clean meeting notes in Markdown.\n"
        "Use exactly these section headers, in order:\n"
        f"{header_list}\n"
        "If a section has no content, write 'None.'\n"
        "Preserve speaker attributions when useful.\n"
        "Be concise and factual."
    )

    client = OpenAI()
    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": instructions},
            {
                "role": "user",
                "content": (
                    "Transcript text:\n"
                    f"{transcript_text}\n\n"
                    "Raw diarized transcript JSON:\n"
                    f"{json.dumps(transcript_json, ensure_ascii=True)}"
                ),
            },
        ],
    )
    text = response.output_text.strip()
    if not text:
        raise RuntimeError("Summary model returned empty output.")
    return text + "\n"


def main() -> int:
    args = parse_args()
    audio_path = Path(args.audio).expanduser().resolve()
    if not audio_path.exists():
        print(f"Audio file not found: {audio_path}", file=sys.stderr)
        return 2

    headers = [h.strip() for h in args.headers.split(",") if h.strip()]
    if not headers:
        headers = DEFAULT_HEADERS

    try:
        ensure_openai_key()
        cli_path = resolve_transcribe_cli()
        out_dir = build_job_dir(Path(args.out_root), audio_path, args.job_id)
        transcript_path = run_transcription(
            cli_path=cli_path,
            audio_path=audio_path,
            out_dir=out_dir,
            language=args.language,
            known_speakers=args.known_speaker,
        )

        transcript_json = json.loads(transcript_path.read_text(encoding="utf-8"))
        transcript_text = build_transcript_text(transcript_json)
        notes = generate_notes_markdown(
            transcript_text=transcript_text,
            transcript_json=transcript_json,
            headers=headers,
            model=args.summary_model,
        )
        notes_path = out_dir / f"{audio_path.stem}.meeting_notes.md"
        notes_path.write_text(notes, encoding="utf-8")

        print(f"TRANSCRIPT_JSON={transcript_path}")
        print(f"MEETING_NOTES_MD={notes_path}")
        return 0
    except Exception as exc:  # pragma: no cover
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
