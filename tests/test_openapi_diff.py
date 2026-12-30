"""Unit tests for skills/release-notes-from-diffs/scripts/openapi_diff.py."""

import contextlib
import copy
import importlib.util
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "release-notes-from-diffs" / "scripts"))

import openapi_diff as od  # noqa: E402


def spec(paths=None, schemas=None):
    return {"openapi": "3.0.3", "info": {"title": "t", "version": "1"}, "paths": paths or {}, "components": {"schemas": schemas or {}}}


def op(**kwargs):
    return {"get": {"responses": {"200": {"description": "ok"}}, **kwargs}}


def body(schema):
    return {"content": {"application/json": {"schema": schema}}}


def kinds(old, new):
    findings, _ = od.diff_specs(old, new)
    return {(f["kind"], f["endpoint"], f["text"]) for f in findings}


class EndpointTests(unittest.TestCase):
    def test_identical_specs_have_no_findings(self):
        s = spec({"/a": op()})
        self.assertEqual(od.diff_specs(s, copy.deepcopy(s))[0], [])

    def test_endpoint_added_and_removed(self):
        found = kinds(spec({"/a": op()}), spec({"/b": op()}))
        self.assertIn((od.BREAKING, "GET /a", "endpoint removed"), found)
        self.assertIn((od.ADDITIVE, "GET /b", "endpoint added"), found)

    def test_method_added_to_existing_path(self):
        new = spec({"/a": {**op(), "post": {"responses": {"201": {"description": "c"}}}}})
        self.assertIn((od.ADDITIVE, "POST /a", "endpoint added"), kinds(spec({"/a": op()}), new))

    def test_deprecation(self):
        found = kinds(spec({"/a": op()}), spec({"/a": op(deprecated=True)}))
        self.assertEqual(found, {(od.DEPRECATION, "GET /a", "marked deprecated")})

    def test_undeprecation_needs_a_person(self):
        found = kinds(spec({"/a": op(deprecated=True)}), spec({"/a": op()}))
        self.assertEqual({k for k, _, _ in found}, {od.CHANGED})


class ParameterTests(unittest.TestCase):
    def param(self, **kw):
        return {"name": "q", "in": "query", "schema": {"type": "string"}, **kw}

    def test_new_optional_parameter_is_additive(self):
        found = kinds(spec({"/a": op()}), spec({"/a": op(parameters=[self.param()])}))
        self.assertEqual({k for k, _, _ in found}, {od.ADDITIVE})

    def test_new_required_parameter_is_breaking(self):
        found = kinds(spec({"/a": op()}), spec({"/a": op(parameters=[self.param(required=True)])}))
        self.assertEqual({k for k, _, _ in found}, {od.BREAKING})

    def test_removed_parameter_is_breaking(self):
        found = kinds(spec({"/a": op(parameters=[self.param()])}), spec({"/a": op()}))
        self.assertEqual({k for k, _, _ in found}, {od.BREAKING})

    def test_became_required(self):
        found = kinds(spec({"/a": op(parameters=[self.param()])}), spec({"/a": op(parameters=[self.param(required=True)])}))
        self.assertEqual(found, {(od.BREAKING, "GET /a", "parameter (query): `q` became required")})

    def test_type_change(self):
        new = self.param()
        new["schema"] = {"type": "integer"}
        found = kinds(spec({"/a": op(parameters=[self.param()])}), spec({"/a": op(parameters=[new])}))
        self.assertEqual({k for k, _, _ in found}, {od.BREAKING})

    def test_path_level_parameters_are_included(self):
        old = spec({"/a": {**op(), "parameters": [self.param()]}})
        self.assertIn(("query", "q"), od.operations_of(old, od.Resolver(old))["GET /a"]["parameters"])

    def test_same_name_in_different_locations_is_distinct(self):
        new = spec({"/a": op(parameters=[self.param(), self.param(**{"in": "header"})])})
        self.assertEqual(len(od.operations_of(new, od.Resolver(new))["GET /a"]["parameters"]), 2)


class SchemaTests(unittest.TestCase):
    def test_new_required_request_property_is_breaking(self):
        old = {"type": "object", "required": ["a"], "properties": {"a": {"type": "string"}}}
        new = {"type": "object", "required": ["a", "b"], "properties": {"a": {"type": "string"}, "b": {"type": "string"}}}
        found = kinds(spec({"/a": {"post": {"requestBody": body(old), "responses": {}}}}), spec({"/a": {"post": {"requestBody": body(new), "responses": {}}}}))
        self.assertEqual(found, {(od.BREAKING, "POST /a", "request body: new required property `b`")})

    def test_new_optional_request_property_is_additive(self):
        old = {"type": "object", "properties": {"a": {"type": "string"}}}
        new = {"type": "object", "properties": {"a": {"type": "string"}, "b": {"type": "string"}}}
        found = kinds(spec({"/a": {"post": {"requestBody": body(old), "responses": {}}}}), spec({"/a": {"post": {"requestBody": body(new), "responses": {}}}}))
        self.assertEqual({k for k, _, _ in found}, {od.ADDITIVE})

    def test_request_enum_removed_is_breaking_and_response_enum_needs_a_person(self):
        old = {"type": "object", "properties": {"s": {"type": "string", "enum": ["a", "b"]}}}
        new = {"type": "object", "properties": {"s": {"type": "string", "enum": ["a"]}}}
        req = kinds(spec({"/a": {"post": {"requestBody": body(old), "responses": {}}}}), spec({"/a": {"post": {"requestBody": body(new), "responses": {}}}}))
        self.assertEqual({k for k, _, _ in req}, {od.BREAKING})
        resp = kinds(spec({"/a": op(responses={"200": {"description": "x", **body(old)}})}), spec({"/a": op(responses={"200": {"description": "x", **body(new)}})}))
        self.assertEqual({k for k, _, _ in resp}, {od.CHANGED})

    def test_ref_is_resolved(self):
        old = spec({"/a": op(responses={"200": {"description": "x", **body({"$ref": "#/components/schemas/U"})}})}, {"U": {"type": "object", "properties": {"id": {"type": "integer"}}}})
        new = copy.deepcopy(old)
        new["components"]["schemas"]["U"]["properties"]["id"]["type"] = "string"
        self.assertEqual({k for k, _, _ in kinds(old, new)}, {od.BREAKING})

    def test_recursive_schema_terminates(self):
        node = {"type": "object", "properties": {"child": {"$ref": "#/components/schemas/Node"}, "n": {"type": "integer"}}}
        s = spec({"/a": op(responses={"200": {"description": "x", **body({"$ref": "#/components/schemas/Node"})}})}, {"Node": node})
        self.assertEqual(od.diff_specs(s, copy.deepcopy(s))[0], [])

    def test_allof_is_merged(self):
        base = {"type": "object", "properties": {"id": {"type": "integer"}}}
        schema = {"allOf": [{"$ref": "#/components/schemas/Base"}, {"type": "object", "properties": {"x": {"type": "string"}}}]}
        s = spec({"/a": op(responses={"200": {"description": "x", **body(schema)}})}, {"Base": base})
        facts = od.operations_of(s, od.Resolver(s))["GET /a"]["responses"]["200"]
        self.assertIn("id", facts)
        self.assertIn("x", facts)

    def test_oneof_is_flagged_not_guessed(self):
        old = spec({"/a": op(responses={"200": {"description": "x", **body({"oneOf": [{"type": "string"}]})}})})
        new = spec({"/a": op(responses={"200": {"description": "x", **body({"oneOf": [{"type": "integer"}]})}})})
        findings, limits = od.diff_specs(old, new)
        self.assertEqual({f["kind"] for f in findings}, {od.CHANGED})
        self.assertTrue(any("oneOf" in limit for limit in limits))

    def test_external_ref_is_reported_as_a_limit(self):
        s = spec({"/a": op(responses={"200": {"description": "x", **body({"$ref": "other.yaml#/X"})}})})
        _, limits = od.diff_specs(s, copy.deepcopy(s))
        self.assertTrue(any("other.yaml" in limit for limit in limits))

    def test_removed_response_code_needs_a_person(self):
        old = spec({"/a": op(responses={"200": {"description": "x"}, "404": {"description": "n"}})})
        new = spec({"/a": op(responses={"200": {"description": "x"}})})
        self.assertEqual({k for k, _, _ in kinds(old, new)}, {od.CHANGED})


class InputAndCliTests(unittest.TestCase):
    def write(self, name, text):
        path = Path(tempfile.mkdtemp()) / name
        path.write_text(text, encoding="utf-8")
        return path

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = od.main([str(a) for a in argv])
        return code, out.getvalue(), err.getvalue()

    def test_json_in_markdown_out(self):
        a = self.write("a.json", json.dumps(spec({"/a": op()})))
        b = self.write("b.json", json.dumps(spec({"/b": op()})))
        code, out, _ = self.run_cli(a, b)
        self.assertEqual(code, 0)
        self.assertIn("## Breaking changes", out)
        self.assertIn("## Not checked", out)

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML is not installed")
    def test_yaml_input(self):
        a = self.write("a.yaml", "openapi: 3.0.3\ninfo: {title: t, version: '1'}\npaths:\n  /a:\n    get:\n      responses: {'200': {description: ok}}\n")
        b = self.write("b.json", json.dumps(spec({})))
        code, out, _ = self.run_cli(a, b, "--fail-on-breaking")
        self.assertEqual(code, 1)
        self.assertIn("endpoint removed", out)

    def test_fail_on_breaking_is_off_by_default(self):
        a = self.write("a.json", json.dumps(spec({"/a": op()})))
        b = self.write("b.json", json.dumps(spec({})))
        self.assertEqual(self.run_cli(a, b)[0], 0)

    def test_json_format(self):
        a = self.write("a.json", json.dumps(spec({"/a": op()})))
        b = self.write("b.json", json.dumps(spec({"/b": op()})))
        data = json.loads(self.run_cli(a, b, "--format", "json")[1])
        self.assertEqual(len(data["findings"]), 2)
        self.assertIn("not_checked", data)

    def test_missing_file_exits_2(self):
        a = self.write("a.json", json.dumps(spec()))
        code, _, err = self.run_cli(a, a.parent / "nope.json")
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)

    def test_not_openapi_exits_2(self):
        a = self.write("a.json", json.dumps(spec()))
        for text, message in (('{"swagger": "2.0"}', "no 'openapi' field"), ('{"openapi": "2.0.1"}', "only 3.x"), ("[1]", "top level")):
            b = self.write("b.json", text)
            code, _, err = self.run_cli(a, b)
            self.assertEqual(code, 2, text)
            self.assertIn(message, err)

    @unittest.skipUnless(importlib.util.find_spec("yaml"), "PyYAML is not installed")
    def test_invalid_yaml_exits_2(self):
        a = self.write("a.json", json.dumps(spec()))
        code, _, err = self.run_cli(a, self.write("b.yaml", "key: [unclosed"))
        self.assertEqual(code, 2)
        self.assertIn("not valid", err)

    def test_non_json_without_pyyaml_exits_2_and_says_how_to_fix_it(self):
        a = self.write("a.json", json.dumps(spec()))
        b = self.write("b.yaml", "openapi: 3.0.3\n")
        with unittest.mock.patch.dict(sys.modules, {"yaml": None}):
            code, _, err = self.run_cli(a, b)
        self.assertEqual(code, 2)
        self.assertIn("pip install pyyaml", err)

    def test_handles_utf8_bom(self):
        path = Path(tempfile.mkdtemp()) / "a.json"
        path.write_bytes(b"\xef\xbb\xbf" + json.dumps(spec()).encode("utf-8"))
        self.assertEqual(od.load_spec(path)["openapi"], "3.0.3")


if __name__ == "__main__":
    unittest.main()
