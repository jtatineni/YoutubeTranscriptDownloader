#!/usr/bin/env python3
"""Download YouTube video transcripts using youtube-transcript-api.

Usage:
    python download_transcript.py <youtube_url_or_video_id> [options]

Examples:
    python download_transcript.py https://www.youtube.com/watch?v=KrSEp116PAo
    python download_transcript.py KrSEp116PAo
    python download_transcript.py KrSEp116PAo --format srt --output transcript.srt
"""

import argparse
import re
import sys

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import JSONFormatter, SRTFormatter, TextFormatter, WebVTTFormatter


def extract_video_id(url_or_id: str) -> str:
    """Extract video ID from a YouTube URL or return as-is if already an ID."""
    patterns = [
        r"(?:v=|/v/|youtu\.be/|/embed/)([a-zA-Z0-9_-]{11})",
    ]
    for pattern in patterns:
        match = re.search(pattern, url_or_id)
        if match:
            return match.group(1)
    # Assume it's already a video ID
    if re.match(r"^[a-zA-Z0-9_-]{11}$", url_or_id):
        return url_or_id
    print(f"Error: Could not extract video ID from '{url_or_id}'", file=sys.stderr)
    sys.exit(1)


FORMATTERS = {
    "text": TextFormatter,
    "json": JSONFormatter,
    "srt": SRTFormatter,
    "vtt": WebVTTFormatter,
}


def main():
    parser = argparse.ArgumentParser(description="Download YouTube video transcripts.")
    parser.add_argument("video", help="YouTube video URL or video ID")
    parser.add_argument(
        "--format",
        choices=FORMATTERS.keys(),
        default="text",
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--lang",
        default="en",
        help="Preferred language code (default: en)",
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file path (default: print to stdout)",
    )
    args = parser.parse_args()

    video_id = extract_video_id(args.video)

    ytt_api = YouTubeTranscriptApi()
    try:
        transcript = ytt_api.fetch(video_id, languages=[args.lang])
    except Exception as e:
        print(f"Error fetching transcript: {e}", file=sys.stderr)
        sys.exit(1)

    formatter = FORMATTERS[args.format]()
    output = formatter.format_transcript(transcript)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Transcript saved to {args.output}")
    else:
        print(output)


if __name__ == "__main__":
    main()
