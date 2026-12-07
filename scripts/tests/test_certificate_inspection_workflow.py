"""The certificate inspection workflow runs only reviewed actions, each at its reviewed commit."""

import re
from pathlib import Path

WORKFLOW = Path(__file__).resolve().parents[2] / ".github/workflows/certificate-inspection.yml"

# The only actions this workflow may run, each at the one commit reviewed for it.
REVIEWED = {
    "actions/checkout": "3d3c42e5aac5ba805825da76410c181273ba90b1",
    "actions/setup-java": "b6effb05e454b25005698d916606bdc6ffcbf961",
    "actions/upload-artifact": "cf430e030ddbb5b0abf93d22962f4752f3646cd9",
}


def text() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def test_every_action_is_a_reviewed_action_at_its_reviewed_commit():
    used = re.findall(r"^\s*(?:- )?uses:\s*([^@\s]+)@(\S+)", text(), re.MULTILINE)
    assert sorted(name for name, _ in used) == sorted(REVIEWED)
    for name, commit in used:
        assert commit == REVIEWED[name], name


def test_the_jdk_is_a_named_distribution_at_an_exact_version():
    java = text().split("actions/setup-java@", 1)[1].split("\n      - ", 1)[0]
    assert "distribution: temurin" in java
    assert "java-version: '17.0.20+8'" in java
    assert "jdkFile" not in java and "cache:" not in java


def test_executable_text_holds_no_expression():
    for run in re.findall(r"^\s+run: (.*)$", text(), re.MULTILINE):
        assert "${{" not in run
