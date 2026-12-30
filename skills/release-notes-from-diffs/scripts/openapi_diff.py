#!/usr/bin/env python3
"""Compare two OpenAPI 3.x documents and list the differences as verified facts.

Usage:
    python openapi_diff.py OLD NEW [--format markdown|json] [--fail-on-breaking]

OLD and NEW are JSON or YAML files. YAML needs PyYAML (`pip install pyyaml`).
Local `$ref` pointers (`#/components/...`) are resolved. External references are
not followed and are reported as limits.

What it reports: added and removed endpoints, new or removed parameters,
parameters that became required, type, format, and enum changes, request and
response properties added, removed, or newly required, removed response codes,
and operations newly marked deprecated.

What it does not do: judge intent, read prose, follow external `$ref` files,
or compare `oneOf`, `anyOf`, and `not` beyond noting that they changed. Every
such limit is listed under "Not checked" in the output.

Exit codes: 0 success, 1 breaking changes found with --fail-on-breaking,
2 input error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HTTP_METHODS = ("get", "put", "post", "delete", "options", "head", "patch", "trace")
MAX_DEPTH = 12

BREAKING = "breaking"
ADDITIVE = "additive"
DEPRECATION = "deprecation"
CHANGED = "changed"  # Needs a person to judge; not classified.


class SpecError(Exception):
    """The input cannot be read as an OpenAPI document."""


def load_spec(path: Path) -> dict:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError as error:
        raise SpecError(f"cannot read {path}: {error}") from error
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as error:
            raise SpecError(f"{path} is not JSON and PyYAML is not installed (pip install pyyaml)") from error
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            raise SpecError(f"{path} is not valid JSON or YAML: {error}") from error
    if not isinstance(data, dict):
        raise SpecError(f"{path} does not contain an object at the top level")
    if "openapi" not in data:
        raise SpecError(f"{path} has no 'openapi' field; only OpenAPI 3.x is supported")
    if not str(data["openapi"]).startswith("3."):
        raise SpecError(f"{path} is OpenAPI {data['openapi']}; only 3.x is supported")
    return data


class Resolver:
    """Resolves local `$ref` pointers and records what it could not resolve."""

    def __init__(self, spec: dict) -> None:
        self.spec = spec
        self.limits: set[str] = set()

    def resolve(self, node, seen: tuple[str, ...] = ()):
        if not (isinstance(node, dict) and "$ref" in node):
            return node, seen
        ref = node["$ref"]
        if not isinstance(ref, str) or not ref.startswith("#/"):
            self.limits.add(f"external or non-local $ref not followed: {ref}")
            return {}, seen
        if ref in seen:
            return {}, seen  # Recursive schema; stop here.
        target = self.spec
        for part in ref[2:].split("/"):
            part = part.replace("~1", "/").replace("~0", "~")
            if not isinstance(target, dict) or part not in target:
                self.limits.add(f"unresolved $ref: {ref}")
                return {}, seen
            target = target[part]
        return self.resolve(target, seen + (ref,))


def flatten_schema(schema, resolver: Resolver, path: str = "", seen: tuple[str, ...] = (), depth: int = 0) -> dict[str, dict]:
    """Return {property path: facts} for a schema. Facts: type, format, enum, required."""
    schema, seen = resolver.resolve(schema, seen)
    if not isinstance(schema, dict) or depth > MAX_DEPTH:
        return {}
    out: dict[str, dict] = {}
    required = set(schema.get("required", [])) if isinstance(schema.get("required"), list) else set()
    properties = dict(schema.get("properties") or {})
    merged_required = set(required)
    for part in schema.get("allOf", []) or []:
        sub = flatten_schema(part, resolver, path, seen, depth + 1)
        for key, facts in sub.items():
            out[key] = facts
    for composition in ("oneOf", "anyOf", "not"):
        if composition in schema:
            marker = f"{path or '(root)'} [{composition}]"
            out[marker] = {"composition": json.dumps(schema[composition], sort_keys=True, default=str)}
            resolver.limits.add(f"{composition} is compared only as a whole, not per option")
    if path and ("type" in schema or "enum" in schema or "format" in schema):
        out.setdefault(path, {})
        entry = out[path]
        for key in ("type", "format"):
            if key in schema:
                entry[key] = schema[key]
        if isinstance(schema.get("enum"), list):
            entry["enum"] = list(schema["enum"])
    for name, sub_schema in properties.items():
        child = f"{path}.{name}" if path else name
        sub = flatten_schema(sub_schema, resolver, child, seen, depth + 1)
        out.update(sub)
        out.setdefault(child, {})["required"] = name in merged_required
    items = schema.get("items")
    if items is not None:
        out.update(flatten_schema(items, resolver, f"{path}[]", seen, depth + 1))
    return out


def schema_facts_of(media: dict, resolver: Resolver) -> dict[str, dict]:
    """Facts for the first JSON-like media type (or the first one) in a content map."""
    if not isinstance(media, dict) or not media:
        return {}
    chosen = next((k for k in media if "json" in k), next(iter(media)))
    body = media[chosen]
    return flatten_schema(body.get("schema", {}) if isinstance(body, dict) else {}, resolver)


def parameters_of(operation: dict, path_item: dict, resolver: Resolver) -> dict[tuple[str, str], dict]:
    merged: dict[tuple[str, str], dict] = {}
    for source in (path_item.get("parameters", []), operation.get("parameters", [])):  # Operation overrides path.
        for raw in source or []:
            param, _ = resolver.resolve(raw)
            if isinstance(param, dict) and "name" in param and "in" in param:
                facts = {"required": bool(param.get("required", False) or param["in"] == "path")}
                schema, _ = resolver.resolve(param.get("schema", {}))
                if isinstance(schema, dict):
                    for key in ("type", "format"):
                        if key in schema:
                            facts[key] = schema[key]
                    if isinstance(schema.get("enum"), list):
                        facts["enum"] = list(schema["enum"])
                merged[(param["in"], param["name"])] = facts
    return merged


def operations_of(spec: dict, resolver: Resolver) -> dict[str, dict]:
    ops: dict[str, dict] = {}
    for route, raw_item in (spec.get("paths") or {}).items():
        item, _ = resolver.resolve(raw_item)
        if not isinstance(item, dict):
            continue
        for method in HTTP_METHODS:
            operation = item.get(method)
            if not isinstance(operation, dict):
                continue
            body, _ = resolver.resolve(operation.get("requestBody", {}))
            responses = {}
            for code, raw_response in (operation.get("responses") or {}).items():
                response, _ = resolver.resolve(raw_response)
                responses[str(code)] = schema_facts_of(response.get("content", {}) if isinstance(response, dict) else {}, resolver)
            ops[f"{method.upper()} {route}"] = {
                "deprecated": bool(operation.get("deprecated", False)),
                "parameters": parameters_of(operation, item, resolver),
                "body": schema_facts_of(body.get("content", {}) if isinstance(body, dict) else {}, resolver),
                "body_required": bool(body.get("required", False)) if isinstance(body, dict) else False,
                "responses": responses,
            }
    return ops


def finding(kind: str, endpoint: str, text: str) -> dict:
    return {"kind": kind, "endpoint": endpoint, "text": text}


def diff_facts(label: str, endpoint: str, old: dict[str, dict], new: dict[str, dict], where: str) -> list[dict]:
    """Compare flattened schemas. `where` is 'request' or 'response'."""
    out: list[dict] = []
    for name in sorted(old.keys() - new.keys()):
        if "composition" in old[name]:
            out.append(finding(CHANGED, endpoint, f"{label}: {name} was removed"))
        else:
            # Removing a request property can break callers that send it; removing a response property breaks readers.
            out.append(finding(BREAKING, endpoint, f"{label}: `{name}` was removed"))
    for name in sorted(new.keys() - old.keys()):
        facts = new[name]
        if "composition" in facts:
            out.append(finding(CHANGED, endpoint, f"{label}: {name} was added"))
        elif where == "request" and facts.get("required"):
            out.append(finding(BREAKING, endpoint, f"{label}: new required property `{name}`"))
        else:
            out.append(finding(ADDITIVE, endpoint, f"{label}: new property `{name}`"))
    for name in sorted(old.keys() & new.keys()):
        before, after = old[name], new[name]
        if "composition" in before or "composition" in after:
            if before.get("composition") != after.get("composition"):
                out.append(finding(CHANGED, endpoint, f"{label}: {name} changed; compare the options by hand"))
            continue
        for key in ("type", "format"):
            if before.get(key) != after.get(key) and (key in before or key in after):
                out.append(finding(BREAKING, endpoint, f"{label}: `{name}` {key} changed from {before.get(key)!r} to {after.get(key)!r}"))
        if before.get("enum") != after.get("enum") and ("enum" in before or "enum" in after):
            old_values, new_values = before.get("enum") or [], after.get("enum") or []
            removed = [v for v in old_values if v not in new_values]
            added = [v for v in new_values if v not in old_values]
            if removed:
                out.append(finding(BREAKING if where == "request" else CHANGED, endpoint, f"{label}: `{name}` enum values removed: {removed}"))
            if added:
                out.append(finding(ADDITIVE if where == "request" else CHANGED, endpoint, f"{label}: `{name}` enum values added: {added}"))
        if where == "request" and not before.get("required") and after.get("required"):
            out.append(finding(BREAKING, endpoint, f"{label}: `{name}` became required"))
        if where == "request" and before.get("required") and not after.get("required"):
            out.append(finding(ADDITIVE, endpoint, f"{label}: `{name}` is no longer required"))
    return out


def diff_specs(old_spec: dict, new_spec: dict) -> tuple[list[dict], list[str]]:
    """Return (findings, limits). Findings are dicts with kind, endpoint, text."""
    old_resolver, new_resolver = Resolver(old_spec), Resolver(new_spec)
    old_ops, new_ops = operations_of(old_spec, old_resolver), operations_of(new_spec, new_resolver)
    findings: list[dict] = []
    for endpoint in sorted(old_ops.keys() - new_ops.keys()):
        findings.append(finding(BREAKING, endpoint, "endpoint removed"))
    for endpoint in sorted(new_ops.keys() - old_ops.keys()):
        findings.append(finding(ADDITIVE, endpoint, "endpoint added"))
    for endpoint in sorted(old_ops.keys() & new_ops.keys()):
        before, after = old_ops[endpoint], new_ops[endpoint]
        if not before["deprecated"] and after["deprecated"]:
            findings.append(finding(DEPRECATION, endpoint, "marked deprecated"))
        if before["deprecated"] and not after["deprecated"]:
            findings.append(finding(CHANGED, endpoint, "no longer marked deprecated"))
        for key in sorted(before["parameters"].keys() - after["parameters"].keys()):
            findings.append(finding(BREAKING, endpoint, f"parameter `{key[1]}` ({key[0]}) removed"))
        for key in sorted(after["parameters"].keys() - before["parameters"].keys()):
            required = after["parameters"][key]["required"]
            findings.append(finding(BREAKING if required else ADDITIVE, endpoint,
                                    f"new {'required ' if required else 'optional '}parameter `{key[1]}` ({key[0]})"))
        for key in sorted(before["parameters"].keys() & after["parameters"].keys()):
            findings += diff_facts(f"parameter ({key[0]})", endpoint,
                                   {key[1]: before["parameters"][key]}, {key[1]: after["parameters"][key]}, "request")
        if not before["body_required"] and after["body_required"]:
            findings.append(finding(BREAKING, endpoint, "request body became required"))
        findings += diff_facts("request body", endpoint, before["body"], after["body"], "request")
        for code in sorted(before["responses"].keys() - after["responses"].keys()):
            findings.append(finding(CHANGED, endpoint, f"response {code} removed"))
        for code in sorted(after["responses"].keys() - before["responses"].keys()):
            findings.append(finding(ADDITIVE, endpoint, f"response {code} added"))
        for code in sorted(before["responses"].keys() & after["responses"].keys()):
            findings += diff_facts(f"response {code}", endpoint, before["responses"][code], after["responses"][code], "response")
    limits = sorted(old_resolver.limits | new_resolver.limits)
    return findings, limits


SECTIONS = (
    (BREAKING, "Breaking changes"),
    (DEPRECATION, "Deprecations"),
    (ADDITIVE, "New or additive"),
    (CHANGED, "Changed, needs a person to judge"),
)


def render_markdown(findings: list[dict], limits: list[str]) -> str:
    lines = ["# OpenAPI differences", "", f"{len(findings)} difference(s) found by a script, not by a model.", ""]
    for kind, title in SECTIONS:
        rows = [f for f in findings if f["kind"] == kind]
        if not rows:
            continue
        lines += [f"## {title}", ""]
        lines += [f"- `{row['endpoint']}`: {row['text']}" for row in rows]
        lines.append("")
    if not findings:
        lines += ["No differences found in the parts this script checks.", ""]
    lines += ["## Not checked", ""]
    lines += [
        "- Descriptions, examples, tags, servers, security schemes, and any other prose or metadata.",
        "- Behavior that the spec does not describe.",
        "- Whether a change is intended.",
    ]
    lines += [f"- {limit}" for limit in limits]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--fail-on-breaking", action="store_true", help="exit 1 if any breaking change is found")
    args = parser.parse_args(argv)
    try:
        findings, limits = diff_specs(load_spec(args.old), load_spec(args.new))
    except SpecError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    if args.format == "json":
        sys.stdout.write(json.dumps({"findings": findings, "not_checked": limits}, indent=2) + "\n")
    else:
        sys.stdout.write(render_markdown(findings, limits))
    return 1 if args.fail_on_breaking and any(f["kind"] == BREAKING for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
