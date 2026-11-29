"""Check SDD milestone records and provide project context to session hooks."""

import argparse
from datetime import date
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

DOCUMENT_STATUSES = ("draft", "in-review", "approved", "superseded")
WORK_STATUSES = ("planned", "active", "blocked", "complete")


class InvalidRecord(ValueError):
    """The project configuration or change record is incomplete."""


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise InvalidRecord(f"duplicate JSON key {key}")
        result[key] = value
    return result


def read_object(path):
    result = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
    if not isinstance(result, dict):
        raise InvalidRecord(f"{path}: expected a JSON object")
    return result


def project_path(root, value, label):
    if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
        raise InvalidRecord(f"{label}: expected a project-relative path")
    relative = PurePosixPath(value)
    if relative.is_absolute() or ".." in relative.parts or "\\" in value or ":" in value:
        raise InvalidRecord(f"{label}: expected a project-relative path")
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise InvalidRecord(f"{label}: path leaves the project")
    return path


def project_root(explicit):
    if explicit:
        return Path(explicit).resolve()
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, check=False,
        )
    except FileNotFoundError:
        return Path.cwd().resolve()
    return Path(result.stdout.rstrip("\n")).resolve() if result.returncode == 0 else Path.cwd().resolve()


def heading_ids(path, prefix):
    ids = set()
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            continue
        if marker:
            fence = marker[1]
            continue
        match = re.match(rf"^ {{0,3}}#{{1,6}}[ \t]+({prefix}-[0-9]+)(?=\s|$)", line)
        if match:
            identifier = match[1]
            if identifier in ids:
                raise InvalidRecord(f"{path}: duplicate heading ID {identifier}")
            ids.add(identifier)
    return ids


def targets(value, label, criteria, errors):
    if not isinstance(value, list) or not value or any(not isinstance(item, str) for item in value):
        errors.append(f"{label}: expected a non-empty list of acceptance IDs")
        return set()
    linked = set(value)
    if len(linked) != len(value):
        errors.append(f"{label}: repeated acceptance ID")
    for identifier in sorted(linked - criteria):
        errors.append(f"{label}: unknown criterion {identifier}")
    return linked & criteria


def check_legacy(root, change, stage):
    directory = project_path(root, change, "change")
    spec = project_path(root, f"{change}/spec.md", "spec")
    task_file = project_path(root, f"{change}/tasks.md", "tasks")
    trace_file = project_path(root, f"{change}/trace.json", "trace")
    criteria = heading_ids(spec, "AC")
    task_ids = heading_ids(task_file, "TASK")
    trace = read_object(trace_file)
    tasks = trace.get("tasks")
    checks = trace.get("checks")
    rules = trace.get("rules", {})
    if not all(isinstance(section, dict) for section in (tasks, checks, rules)):
        raise InvalidRecord("trace.json: tasks, checks and rules must be objects")

    errors = []
    if not criteria:
        errors.append("spec.md: define at least one AC-<number> heading")
    for identifier in sorted(task_ids - tasks.keys()):
        errors.append(f"{identifier}: missing task mapping in trace.json")
    for identifier in sorted(tasks.keys() - task_ids):
        errors.append(f"{identifier}: no matching task heading")
    tasked = set()
    for identifier, links in tasks.items():
        coverage = targets(links, identifier, criteria, errors)
        if identifier in task_ids:
            tasked.update(coverage)

    checked = set()
    for identifier, entry in checks.items():
        if not re.fullmatch(r"CHECK-[0-9]+", identifier) or not isinstance(entry, dict):
            errors.append(f"{identifier}: expected CHECK-<number> and a check object")
            continue
        if entry.get("kind") not in ("test", "eval", "manual"):
            errors.append(f"{identifier}: kind must be test, eval or manual")
        checked.update(targets(entry.get("covers"), identifier, criteria, errors))
        artifact = entry.get("artifact")
        if artifact is not None or stage == "verify":
            try:
                path = project_path(root, artifact, f"{identifier} artifact")
                if stage == "verify" and not path.is_file():
                    errors.append(f"{identifier}: missing verification file {artifact}")
            except InvalidRecord as exc:
                errors.append(str(exc))

    if rules:
        config_path = project_path(root, ".spec-driven-development.json", "project configuration")
        config = read_object(config_path) if config_path.is_file() else {}
        constitution = project_path(
            root, config.get("constitution", ".planning/constitution.md"), "constitution"
        )
        rule_ids = heading_ids(constitution, "RULE")
        for identifier, links in rules.items():
            if identifier not in rule_ids:
                errors.append(f"{identifier}: no matching constitution heading")
            targets(links, identifier, criteria, errors)

    for identifier in sorted(criteria - tasked):
        errors.append(f"{identifier}: no implementation task")
    for identifier in sorted(criteria - checked):
        errors.append(f"{identifier}: no planned verification")
    if errors:
        raise InvalidRecord("\n".join(errors))
    print(f"SDD {stage}: {directory.relative_to(root)} ({len(criteria)} criteria, {len(checks)} checks)")


def markdown(path):
    """Read document content, excluding fenced examples."""
    lines = []
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            lines.append(line)
    return "\n".join(lines)


def fields(text):
    return dict(re.findall(r"^- ([A-Za-z]+):[ \t]*(.*)$", text, re.MULTILINE))


def sections(text):
    return {
        match[1].strip(): match[2].strip()
        for match in re.finditer(r"^## ([^\n]+)\n(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    }


def require_sections(parts, names, label, errors):
    for name in names:
        if not parts.get(name):
            errors.append(f"{label}: missing or empty {name} section")


def check_milestone(root, record, stage):
    directory = project_path(root, record, "milestone")
    milestone = directory.name
    if not re.fullmatch(r"M[0-9]+", milestone):
        raise InvalidRecord("milestone directory must be named M<number>")
    # Paths are resolved individually so symlinked files retain the project boundary.
    planning = directory.parent.parent
    for path in (
        planning / "intent.md", planning / "constitution.md",
        directory / "intent.md", directory / "design.md", directory / "spec.md",
        directory / "bolts/000-index.md",
    ):
        relative = path.relative_to(root).as_posix()
        if not project_path(root, relative, relative).is_file():
            raise InvalidRecord(f"missing planning file {relative}")

    spec_path = directory / "spec.md"
    criteria = heading_ids(spec_path, "AC")
    spec = markdown(spec_path)
    errors = []
    for path in (planning / "intent.md", planning / "constitution.md", directory / "design.md", spec_path):
        status = fields(markdown(path).split("\n## ", 1)[0]).get("Status")
        if status not in DOCUMENT_STATUSES:
            errors.append(f"{path.relative_to(root)}: Status must be one of {', '.join(DOCUMENT_STATUSES)}")
    milestone_status = fields(markdown(directory / "intent.md").split("\n## ", 1)[0]).get("Status")
    if milestone_status not in WORK_STATUSES:
        errors.append(f"{record}/intent.md: Status must be one of {', '.join(WORK_STATUSES)}")
    require_sections(sections(spec), (
        "User stories", "Acceptance criteria", "Non-functional requirements",
        "Edge cases", "Constraints", "Out of scope", "Decisions", "Open questions",
    ), "spec.md", errors)
    if not criteria:
        errors.append("spec.md: define at least one AC-<number> heading")

    acceptance = sections(spec).get("Acceptance criteria", "")
    criterion_blocks = {
        match[1]: match[2]
        for match in re.finditer(
            r"^### (AC-[0-9]+)(?:[^\n]*)\n(.*?)(?=^### |\Z)",
            acceptance, re.MULTILINE | re.DOTALL,
        )
    }
    for identifier in sorted(criteria):
        block = criterion_blocks.get(identifier, "")
        if not re.search(r"^- Verification:[ \t]*\S", block, re.MULTILINE):
            errors.append(f"{identifier}: missing Verification field under Acceptance criteria")
        if stage == "verify":
            evidence = re.search(r"^- Evidence:[ \t]*(.+)$", block, re.MULTILINE)
            links = re.findall(r"\]\(([^)]+)\)", evidence[1]) if evidence else []
            if not links:
                errors.append(f"{identifier}: missing project-relative Evidence file link")
            for link in links:
                try:
                    path = project_path(root, link, f"{identifier} evidence")
                    if not path.is_file():
                        errors.append(f"{identifier}: missing evidence file {link}")
                except InvalidRecord as exc:
                    errors.append(str(exc))

    bolt_dir = project_path(root, f"{record}/bolts", "bolts")
    index_path = project_path(root, f"{record}/bolts/000-index.md", "index")
    index = markdown(index_path)
    rows = {}
    for line in index.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and re.fullmatch(r"M[0-9]+/B[0-9]{3}", cells[0]):
            if len(cells) != 5:
                errors.append(f"index: {cells[0]} must have five columns")
                continue
            if cells[0] in rows:
                errors.append(f"index: duplicate ID {cells[0]}")
            rows[cells[0]] = cells
    covered = set()
    found = set()
    for file in sorted(bolt_dir.iterdir()):
        if file.name == "000-index.md":
            continue
        if file.suffix != ".md":
            continue
        file = project_path(root, f"{record}/bolts/{file.name}", "bolt")
        match = re.fullmatch(rf"{milestone.lower()}-([0-9]{{3}})-[a-z0-9]+(?:-[a-z0-9]+)*\.md", file.name)
        if not match or match[1] == "000":
            errors.append(f"{file.name}: expected {milestone.lower()}-nnn-task-name.md with nnn from 001")
            continue
        identifier = f"{milestone}/B{match[1]}"
        if identifier in found:
            errors.append(f"{identifier}: duplicate bolt number")
        found.add(identifier)
        text = markdown(file)
        if not re.match(rf"^# {milestone} - \S", text):
            errors.append(f"{file.name}: expected # {milestone} - Bolt title")
        meta = fields(text.split("\n## ", 1)[0])
        for field in ("Status", "Date", "ID", "Covers", "Branch", "PR"):
            if not meta.get(field):
                errors.append(f"{identifier}: missing {field} metadata")
        if meta.get("ID") != identifier:
            errors.append(f"{file.name}: ID must be {identifier}")
        status = meta.get("Status")
        if status not in WORK_STATUSES:
            errors.append(f"{identifier}: invalid Status")
        try:
            date.fromisoformat(meta.get("Date", ""))
        except ValueError:
            errors.append(f"{identifier}: Date must be YYYY-MM-DD")
        links = set(re.findall(r"\bAC-[0-9]+\b", meta.get("Covers", "")))
        targets(sorted(links), identifier, criteria, errors)
        covered.update(links & criteria)
        row = rows.get(identifier)
        if row is None:
            errors.append(f"{identifier}: missing index row")
        else:
            if f"]({file.name})" not in row[1]:
                errors.append(f"{identifier}: index must link to {file.name}")
            if row[2] != status:
                errors.append(f"{identifier}: index status differs from bolt")
            if set(re.findall(r"\bAC-[0-9]+\b", row[3])) != links:
                errors.append(f"{identifier}: index coverage differs from bolt")

        parts = sections(text)
        require_sections(parts, (
            "Goal", "Scope", "Done", "Remaining", "Follow-up", "Open questions", "Subtaskuri",
        ), identifier, errors)
        for section in ("Done", "Remaining", "Follow-up", "Subtaskuri"):
            body = parts.get(section, "")
            if body and body.lower() != "none" and not re.search(r"^\s*- \[[ xX]\] \S", body, re.MULTILINE):
                errors.append(f"{identifier}: {section} needs checkboxes or None")
        subtask_ids = re.findall(r"^\s*- \[[ xX]\] (T[0-9]+) - \S", parts.get("Subtaskuri", ""), re.MULTILINE)
        subtask_lines = re.findall(r"^\s*- \[[ xX]\] \S", parts.get("Subtaskuri", ""), re.MULTILINE)
        if len(subtask_ids) != len(subtask_lines) or len(subtask_ids) != len(set(subtask_ids)):
            errors.append(f"{identifier}: subtasks need unique T<number> IDs")
        if status == "complete" or stage == "verify":
            if status != "complete":
                errors.append(f"{identifier}: bolt is not complete")
            for section in ("Done", "Remaining", "Subtaskuri"):
                if re.search(r"^\s*- \[ \]", parts.get(section, ""), re.MULTILINE):
                    errors.append(f"{identifier}: unchecked items in {section}")
    for identifier in sorted(rows.keys() - found):
        errors.append(f"{identifier}: index row has no bolt file")
    for identifier in sorted(criteria - covered):
        errors.append(f"{identifier}: no covering bolt")
    if errors:
        raise InvalidRecord("\n".join(errors))
    print(f"SDD {stage}: {record} ({len(criteria)} criteria, {len(found)} bolts)")


def check(root, record, stage):
    directory = project_path(root, record, "record")
    if (directory / "bolts").is_dir() or re.fullmatch(r"M[0-9]+", directory.name):
        check_milestone(root, record, stage)
    else:
        check_legacy(root, record, stage)


def session(root):
    config_path = project_path(root, ".spec-driven-development.json", "project configuration")
    if not config_path.is_file():
        return
    config = read_object(config_path)
    context = ["For work covered by this project's SDD process, use the project guidance and the SDD skill."]
    for key, label in (("intent", "Project intent"), ("constitution", "Project rules"), ("milestones", "Milestones"), ("changes", "Change records")):
        if key in config:
            path = project_path(root, config[key], key)
            context.append(f"{label}: {path.relative_to(root).as_posix()}")
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": "\n".join(context),
        }
    }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check_parser = commands.add_parser("check", help="validate milestone and bolt records")
    check_parser.add_argument("change", help="project-relative milestone directory, such as .planning/milestones/M0")
    check_parser.add_argument("--stage", choices=("plan", "verify"), default="plan")
    check_parser.add_argument("--root")
    session_parser = commands.add_parser("session", help="emit optional SessionStart context")
    session_parser.add_argument("--root")
    args = parser.parse_args()
    try:
        root = project_root(args.root)
        if args.command == "check":
            check(root, args.change, args.stage)
        else:
            session(root)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"SDD: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
