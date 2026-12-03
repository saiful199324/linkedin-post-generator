"""Command-line interface for the LinkedIn post generator."""

import argparse
import sys

from pydantic import ValidationError

from config.settings import ConfigurationError, Settings
from schemas.models import PostRequest
from workflows.linkedin_workflow import build_workflow


def main() -> int:
    """Collect input, run the shared workflow, and return an exit status."""
    # Explicit UTF-8 also keeps non-Latin posts intact in redirected output.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="Generate a LinkedIn post with AI.")
    parser.add_argument("--topic", help="Topic to write about")
    parser.add_argument("--language", help="Language to write in")
    args = parser.parse_args()

    try:
        topic = args.topic if args.topic is not None else input("Topic: ")
        language = args.language if args.language is not None else input("Language: ")
        request = PostRequest(topic=topic, language=language)
        settings = Settings.from_env()
    except (EOFError, ValidationError):
        print("Enter a non-empty topic and language.", file=sys.stderr)
        return 2
    except ConfigurationError as error:
        print(error, file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("\nGeneration cancelled.", file=sys.stderr)
        return 130

    try:
        result = build_workflow(settings).run(request)
    except KeyboardInterrupt:
        print("\nGeneration cancelled.", file=sys.stderr)
        return 130

    print(f"Topic: {result['topic']}")
    print(f"Language: {result['language']}")
    if "category" in result:
        print(f"Router classification: {result['category']}")
        print(f"Classification reason: {result['classification_reason']}")
        print(f"Selected writer: {result['selected_agent']}")
    if "error" in result:
        status = "Failed" if result.get("validation_passed") is False else "Incomplete"
        print(f"Validation: {status}")
        print(result["error"], file=sys.stderr)
        if result.get("validation_feedback"):
            print(result["validation_feedback"], file=sys.stderr)
        return 1

    print(f"Validation: Passed ({result['retry_count']} regenerations)")
    print(f"\nLinkedIn post\n\n{result['generated_post']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
