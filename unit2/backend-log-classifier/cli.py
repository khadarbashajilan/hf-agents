"""Read a single backend log and print its classification."""

import argparse
import os
import sys

from hf_openrouter import PaidModelError
from httpx import RequestError
from langchain_core.exceptions import OutputParserException
from openrouter.errors import OpenRouterError
from pydantic import ValidationError

from graph import build_graph

PROVIDER_ERRORS = {
    400: "Invalid model or unsupported JSON Schema output. Check OPENROUTER_MODEL.",
    401: "OpenRouter authentication failed. Check OPENROUTER_API_KEY.",
    402: "OpenRouter credits or the API key spending limit blocked the request.",
    403: "OpenRouter denied access. Check the API key and model permissions.",
    404: "OpenRouter could not find the model or a compatible provider.",
    422: "OpenRouter rejected the model or its structured-output parameters.",
    429: "OpenRouter rate limit reached.",
}


def read_log(parser: argparse.ArgumentParser) -> str:
    """Read a positional argument or prompt for a log, preserving whitespace."""
    parser.add_argument("log", nargs="?", help="one raw backend log message")
    args = parser.parse_args()
    log = args.log if args.log is not None else input("Enter backend log: ")
    if not log.strip():
        parser.error("Enter a non-empty backend log.")
    return log


def main() -> int:
    """Run one classification and report failures without raw API responses."""
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        log = read_log(parser)
        if not os.getenv("OPENROUTER_API_KEY", "").strip():
            parser.error("OPENROUTER_API_KEY is missing from this process.")
        result = build_graph().invoke({"log": log})
    except EOFError:
        parser.error("Enter a non-empty backend log.")
    except KeyboardInterrupt:
        print("\nClassification interrupted.", file=sys.stderr)
        return 130
    except PaidModelError as error:
        parser.exit(2, f"{error}\n")
    except (OutputParserException, ValidationError):
        parser.exit(1, "OpenRouter returned an invalid structured response.\n")
    except RequestError:
        parser.exit(1, "Could not connect to OpenRouter or the request timed out.\n")
    except OpenRouterError as error:
        message = PROVIDER_ERRORS.get(error.status_code, "OpenRouter request failed.")
        parser.exit(1, f"{message}\n")
    except ValueError:
        parser.exit(1, "OpenRouter returned an unusable response. Check model availability.\n")

    print(f"\nSeverity : {result['severity']}")
    print(f"Reason   : {result['reason']}")
    print(f"Action   : {result['action']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
