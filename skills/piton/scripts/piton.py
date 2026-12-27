#!/usr/bin/env python3
"""Piton workspace client. Mutations require preflight and explicit application."""

import argparse
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import UUID


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def fail(text):
    raise SystemExit(text)


def origin():
    url = os.environ.get("PITON_URL", "https://pitonflow.com").rstrip("/")
    p = urlsplit(url)
    if not p.hostname or p.username is not None or p.path or p.query or p.fragment:
        fail("PITON_URL must be a bare origin without credentials.")
    if p.scheme != "https" and not (
        p.scheme == "http" and p.hostname in ("localhost", "127.0.0.1", "::1")
    ):
        fail("Use HTTPS or a loopback HTTP endpoint.")
    return url


def api(path, body=None):
    key = os.environ.get("PITON_API_KEY", "").strip()
    if not key:
        fail("Configure PITON_API_KEY in the local environment.")
    request = Request(
        origin() + "/api/v1/" + path,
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
                help="Include inputs, outputs and checkpoints",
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


def main(a):
    if a.op in ("workflows", "workers"):
        return api(a.op)
    if a.op == "runs":
        if not 1 <= a.limit <= 200 or a.offset < 0:
            fail("Use limit 1..200 and offset >= 0.")
        return api(
            "runs?"
            + urlencode(
                {k: v for k, v in vars(a).items() if k != "op" and v is not None}
            )
        )
    body = {}
    if a.op == "start":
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
        route = "runs/" + str(a.run_id)
        detail = api(route)
        run = detail["run"]
        if a.op == "get":
            if not a.details:
                for field in ("input", "output", "resume"):
                    run.pop(field, None)
                for step in run.get("steps") or []:
                    for field in ("checkpoint", "resume"):
                        step.pop(field, None)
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
            "origin": origin(),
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
