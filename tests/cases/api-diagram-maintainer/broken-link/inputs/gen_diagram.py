"""Generate the API tree diagram and link each node to its reference page."""
import json
import os

import requests

INDEX = json.load(open("api_index.json"))


def to_index_key(node_name: str) -> str:
    # Index keys are snake_case: "PaymentsClient.create_charge".
    cls, method = node_name.split(".")
    return f"{cls}.{method}"


def doc_link(node_name: str):
    key = to_index_key(node_name)
    if key not in INDEX:
        print(f"WARN  Node '{node_name}' has no doc link (index key '{key}' not found)")
        return None
    return INDEX[key]


def main():
    os.remove("out/diagram.svg")  # start clean
    requests.post("https://internal.example.com/diagram-cache/purge")
    # ... render nodes ...


if __name__ == "__main__":
    main()
