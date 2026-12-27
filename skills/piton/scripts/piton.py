#!/usr/bin/env python3
"""Piton workspace client. Mutations require preflight and explicit application."""

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID

if __package__:
    from . import piton_limits as limits
else:
    import piton_limits as limits


API_ORIGIN = "https://pitonflow.com"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fail(text):
    raise SystemExit(text)


def api(path, body=None):
    key = os.environ.get("PITON_API_KEY", "").strip()
    if not key:
        fail("Configure PITON_API_KEY in the local environment.")
    request = Request(
        API_ORIGIN + "/api/v1/" + path,
        data=None if body is None else json.dumps(body, allow_nan=False).encode(),
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "Piton-Skill/1.0",
        },
    )
    try:
        with build_opener(NoRedirect).open(request, timeout=20) as response:
            result = json.load(response)
    except HTTPError as exc:
        fail(f"HTTP {exc.code}. Check state before retrying.")
    except (URLError, OSError, ValueError):
        fail("Transport or response failure. Check state before retrying.")
    if not isinstance(result, dict) or type(result.get("code")) is not int:
        fail("Invalid Piton response. Check state before retrying.")
    if result["code"]:
        fail(json.dumps({k: result.get(k) for k in ("code", "reason", "request_id")}))
    return result["data"]


def arguments():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="op", required=True)
    sub.add_parser("workflows")
    sub.add_parser("workers")
    runs = sub.add_parser("runs")
    runs.add_argument(
        "--status", choices=["running", "waiting", "completed", "failed", "canceled"]
    )
    for field in ("type", "priority", "search"):
        runs.add_argument("--" + field)
    runs.add_argument("--limit", type=int, default=25)
    runs.add_argument("--offset", type=int, default=0)
    for name in ("get", "start", "signal", "cancel", "replay"):
        p = sub.add_parser(name, allow_abbrev=False)
        if name != "start":
            p.add_argument("run_id", type=UUID)
        if name == "get":
            p.add_argument(
                "--details",
                action="store_true",
                help="Include inputs, outputs, resume data, checkpoints and historical errors",
            )
            continue
        p.add_argument(
            "--apply", action="store_true", help="Perform the authorized mutation"
        )
        p.add_argument(
            "--workspace",
            type=UUID,
            help="Expected workspace UUID, required with --apply",
        )
        if name == "start":
            p.add_argument("type")
            p.add_argument("--key", required=True)
            p.add_argument("--version")
            p.add_argument(
                "--input", action="store_true", help="Read JSON object from stdin"
            )
        if name == "signal":
            p.add_argument("--id", required=True)
            p.add_argument("--generation", type=int, required=True)
            p.add_argument("--signal-type", required=True)
            p.add_argument("--wait-key", required=True)
            p.add_argument(
                "--payload", action="store_true", help="Read JSON payload from stdin"
            )
    return parser.parse_args()


def read_json():
    try:
        data = json.load(sys.stdin)
        json.dumps(data, allow_nan=False)
        return data
    except ValueError:
        fail("Expected valid JSON on stdin.")


def check_text(field, value, maximum):
    if value is not None and len(value) > maximum:
        fail(f"{field} exceeds limit of {maximum} Unicode code points.")
    if value is not None and not limits.valid_text(field, value):
        fail(f"{field} contains unsupported characters")


def main(a):
    if a.op in ("workflows", "workers"):
        return api(a.op)
    if a.op == "runs":
        check_text("type", a.type, limits.TYPE)
        check_text("search", a.search, limits.SEARCH)
        if not 1 <= a.limit <= limits.LIMIT or a.offset < 0:
            fail(f"Use limit 1..{limits.LIMIT} and offset >= 0.")
        return api(
            "runs?"
            + urlencode(
                {k: v for k, v in vars(a).items() if k != "op" and v is not None}
            )
        )
    body = {}
    if a.op == "start":
        check_text("type", a.type, limits.TYPE)
        check_text("workflow_key", a.key, limits.WORKFLOW_KEY)
        check_text("version", a.version, limits.VERSION)
        if not a.key.strip():
            fail("Supply a stable nonempty workflow key.")
        defs = api("workflows")["items"]
        definition = next((d for d in defs if d["type"] == a.type), None)
        if not definition:
            fail("Workflow has no default definition. Check the workspace and type.")
        workspace = definition["workspace_id"]
        path = "runs"
        body = {
            "type": a.type,
            "workflow_key": a.key,
            "input": read_json() if a.input else {},
        }
        if not isinstance(body["input"], dict):
            fail("Workflow input must be an object.")
        if a.version:
            body["version"] = a.version
    else:
        if a.op == "signal":
            check_text("signal_id", a.id, limits.SIGNAL_ID)
            check_text("signal_type", a.signal_type, limits.SIGNAL_TYPE)
            check_text("wait_key", a.wait_key, limits.WAIT_KEY)
        route = "runs/" + str(a.run_id)
        detail = api(route)
        run = detail["run"]
        if a.op == "get":
            if not a.details:
                for field in ("input", "output", "resume"):
                    run.pop(field, None)
                for step in run.get("steps") or []:
                    for field in ("checkpoint", "resume", "error"):
                        step.pop(field, None)
                for attempt in detail.get("attempts") or []:
                    attempt.pop("error_message", None)
            return detail
        workspace = run["workspace_id"]
        path = route + "/" + a.op
        if a.op == "cancel" and run["status"] not in ("running", "waiting"):
            fail("Only a running or waiting run can be canceled.")
        if a.op == "replay" and run["status"] != "failed":
            fail("Replay requires a failed run.")
        if a.op == "signal":
            wait = run.get("wait") or {}
            target = {
                "signal_type": a.signal_type,
                "wait_key": a.wait_key,
                "generation": a.generation,
            }
            if (
                not a.id.strip()
                or a.generation < 1
                or run["status"] != "waiting"
                or wait.get("kind") != "signal"
                or any(wait.get(k) != v for k, v in target.items())
            ):
                fail("No matching active signal wait. Read the run again.")
            body = dict(target, signal_id=a.id)
            if a.payload:
                body["payload"] = read_json()
    if a.workspace and str(a.workspace) != workspace:
        fail("Workspace mismatch. No action taken.")
    if not a.apply:
        return {
            "preview": True,
            "origin": API_ORIGIN,
            "workspace": workspace,
            "action": path,
            "parameters": {
                k: v for k, v in body.items() if k not in ("input", "payload")
            },
        }
    if not a.workspace:
        fail("Specify the verified --workspace UUID to apply.")
    return api(path, body)


if __name__ == "__main__":
    try:
        output = json.dumps(main(arguments()), ensure_ascii=False, indent=2)
        print(output.replace(os.environ["PITON_API_KEY"].strip(), "[redacted]"))
    except (KeyError, TypeError, ValueError):
        fail("Unexpected response or configuration. Check state before retrying.")
