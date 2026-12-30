#!/usr/bin/env python3
"""
Architect CLI: Hierarchical Platform Architecture & Feature Management Tool
Provides instant codebase mapping, topological graphing, automated feature scaffolding,
and schema verification across all platform pillars.

Commands:
  python tools/architect.py map           - Prints the complete hierarchical system topology
  python tools/architect.py graph         - Generates ARCHITECTURE_TOPOLOGY.md diagram
  python tools/architect.py scaffold      - Scaffolds a new modular feature with INDEX.md manifest
  python tools/architect.py verify        - Validates all hierarchical links, routes, and manifests
  python tools/architect.py summary       - Prints quick stats of pillars, features, routes, and DB tables
"""

import os
import sys
import argparse
from pathlib import Path
import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PILLARS = {
    "academic-hub": {
        "title": "Pillar 1: Academic Classroom & Curriculum Hub",
        "path": "src/academic-hub",
        "description": "Google Classroom & Canvas hybrid: course management, gradebook, syllabi, proctored exams."
    },
    "dev-workspace": {
        "title": "Pillar 2: Dev Code-Workspace",
        "path": "src/dev-workspace",
        "description": "VS Code / Cloud IDE hybrid: 3-pane layout, Monaco editor, hybrid WASM / K8s engine."
    },
    "arena-competitions": {
        "title": "Pillar 3: Arena, Seminars & Live Competitions",
        "path": "src/arena-competitions",
        "description": "CTF challenge portal, live WebSocket leaderboards, synchronized seminar keynote."
    },
    "platform-observability": {
        "title": "Cross-Cutting: Observability & Security Audit Matrix",
        "path": "src/platform-observability",
        "description": "Prometheus metrics, SLO alerts, tamper-evident exam & academic audit logs, tenant billing."
    }
}


def find_all_manifests():
    """Scans PROJECT_ROOT for all INDEX.md files containing YAML frontmatter."""
    manifests = []
    for root, dirs, files in os.walk(PROJECT_ROOT):
        # Ignore node_modules, .git, venv, dist, cache
        if any(ign in root for ign in ["node_modules", ".git", ".venv", "dist", "__pycache__", "build"]):
            continue
        if "INDEX.md" in files:
            file_path = Path(root) / "INDEX.md"
            data = parse_manifest(file_path)
            if data:
                manifests.append((file_path, data))
    return manifests


def parse_manifest(file_path: Path):
    """Extracts and parses YAML frontmatter from an INDEX.md file."""
    try:
        content = file_path.read_text(encoding="utf-8")
        if not content.startswith("---"):
            return None
        parts = content.split("---", 2)
        if len(parts) < 3:
            return None
        frontmatter = yaml.safe_load(parts[1])
        body = parts[2].strip()
        return {
            "metadata": frontmatter or {},
            "body": body,
            "path": file_path.relative_to(PROJECT_ROOT)
        }
    except Exception as e:
        print(f"[WARN] Error reading {file_path}: {e}", file=sys.stderr)
        return None


def cmd_map(args):
    """Prints a clean tree view of the platform hierarchy."""
    print("\n" + "=" * 76)
    print("      ACE 2.0 ACADEMIC PLATFORM: HIERARCHICAL TOPOLOGY MAP      ")
    print("=" * 76)

    manifests = find_all_manifests()
    if not manifests:
        print("\nNo INDEX.md manifests found. Run 'python tools/architect.py init' to seed manifests.")
        return

    # Group by domain / pillar
    by_pillar = {}
    for p_path, data in manifests:
        meta = data["metadata"]
        pillar = meta.get("domain", "shared")
        by_pillar.setdefault(pillar, []).append((p_path, meta))

    for pillar, items in by_pillar.items():
        pillar_info = PILLARS.get(pillar, {"title": pillar.upper()})
        print(f"\n[PILLAR] [{pillar.upper()}] - {pillar_info.get('title')}")
        for p_path, meta in items:
            name = meta.get("feature", meta.get("name", p_path.parent.name))
            routes = meta.get("routes", [])
            db_tables = meta.get("database_tables", [])
            print(f"   |-- [FEATURE] {name} ({meta.get('role', 'any')})")
            print(f"   |   |-- Manifest: {p_path.relative_to(PROJECT_ROOT)}")
            if routes:
                route_strs = [r.get("path", str(r)) if isinstance(r, dict) else str(r) for r in routes]
                print(f"   |   |-- Routes: {', '.join(route_strs[:3])}{' ...' if len(route_strs) > 3 else ''}")
            if db_tables:
                print(f"   |   |-- Tables: {', '.join(db_tables)}")
            deps = meta.get("dependencies", [])
            if deps:
                print(f"   |   `-- Depends on: {', '.join(deps)}")

    print("\n" + "=" * 76)
    print("Run 'python tools/architect.py graph' to output ARCHITECTURE_TOPOLOGY.md")
    print("=" * 76 + "\n")


def cmd_summary(args):
    """Outputs summary metrics of documented features and endpoints."""
    manifests = find_all_manifests()
    total_manifests = len(manifests)
    total_routes = 0
    total_tables = set()

    for _, data in manifests:
        meta = data["metadata"]
        routes = meta.get("routes", [])
        total_routes += len(routes)
        for t in meta.get("database_tables", []):
            total_tables.add(t)

    print("\n--- Platform Hierarchy Summary ---")
    print(f"Total Architecture Manifests: {total_manifests}")
    print(f"Total Documented Routes:      {total_routes}")
    print(f"Total Tracked DB Tables:      {len(total_tables)} ({', '.join(sorted(total_tables)[:6])}...)")
    print(f"Managed Pillars:              {len(PILLARS)}")
    print("----------------------------------\n")


def cmd_scaffold(args):
    """Generates a new feature folder with a valid INDEX.md and code stubs."""
    pillar = args.pillar
    name = args.name.lower().replace(" ", "-")

    if pillar not in PILLARS:
        print(f"Error: Unknown pillar '{pillar}'. Must be one of: {', '.join(PILLARS.keys())}")
        sys.exit(1)

    target_dir = PROJECT_ROOT / PILLARS[pillar]["path"] / name
    if target_dir.exists():
        print(f"Error: Directory already exists at {target_dir}")
        sys.exit(1)

    target_dir.mkdir(parents=True, exist_ok=True)

    # 1. Write INDEX.md manifest
    index_content = f"""---
domain: {pillar}
feature: {name}
parent: {PILLARS[pillar]['path']}/INDEX.md
role: {args.role}
status: active
routes:
  - path: /{args.route_prefix}/{name}
    role: {args.role}
    description: "Primary interface for {name}"
database_tables:
  - {name.replace('-', '_')}
dependencies:
  - src/api-gateway/src/presentation
tools_provided:
  - inspect_{name.replace('-', '_')}
---

# Feature: {name.replace('-', ' ').title()}

## 1. Overview
High-density academic component for {name}. Part of **{PILLARS[pillar]['title']}**.

## 2. Data Flow & Integration Contract
- **Client Interface**: `src/frontend-web/src/pages/{name.title().replace('-', '')}Page.tsx`
- **Backend API**: `src/api-gateway/src/presentation/{name.replace('-', '_')}_router.py`
- **Database Schema**: Table `{name.replace('-', '_')}` in SQLite / Supabase

## 3. Maintenance & Debugging Notes
- Follow strict academic theme (Deep Navy, Slate, Parchment, Crimson accent).
- Do not use fluorescent/neon styling.
"""
    (target_dir / "INDEX.md").write_text(index_content, encoding="utf-8")

    # 2. Write Component Stub
    component_stub = f"""import React from 'react';

export const {name.title().replace('-', '')}View: React.FC = () => {{
  return (
    <div className="p-6 bg-slate-900 border border-slate-800 rounded-lg text-slate-100">
      <h2 className="text-lg font-semibold text-slate-200 border-b border-slate-800 pb-2 mb-4">
        {name.replace('-', ' ').title()}
      </h2>
      <p className="text-sm text-slate-400">
        Modular academic component scaffolded by architect.py.
      </p>
    </div>
  );
}};
"""
    (target_dir / f"{name.title().replace('-', '')}View.tsx").write_text(component_stub, encoding="utf-8")

    print(f"\n[OK] Successfully scaffolded new feature '{name}' in {target_dir.relative_to(PROJECT_ROOT)}:")
    print(f"     ├── INDEX.md (Hierarchical Manifest)")
    print(f"     └── {name.title().replace('-', '')}View.tsx (Component Stub)")
    print(f"\nRun 'python tools/architect.py verify' to confirm system integrity.\n")


def cmd_verify(args):
    """Validates that all manifests follow the schema and referenced paths exist."""
    print("\nVerifying platform manifests and links...")
    manifests = find_all_manifests()
    errors = []

    for path, data in manifests:
        meta = data.get("metadata", {})
        if not meta.get("domain"):
            errors.append(f"{path}: Missing 'domain' field in frontmatter.")
        if not meta.get("feature") and not meta.get("name"):
            errors.append(f"{path}: Missing 'feature' or 'name' field in frontmatter.")

        # Verify parent link if specified
        parent = meta.get("parent")
        if parent:
            parent_path = PROJECT_ROOT / parent
            if not parent_path.exists():
                errors.append(f"{path}: Parent manifest not found at '{parent}'.")

    if errors:
        print(f"\n[FAIL] Found {len(errors)} manifest integrity issues:")
        for err in errors:
            print(f"  [ERROR] {err}")
        sys.exit(1)
    else:
        print(f"[OK] All {len(manifests)} manifests verified successfully with 0 errors!\n")


def cmd_graph(args):
    """Outputs a comprehensive markdown topology document with Mermaid graph."""
    manifests = find_all_manifests()
    out_file = PROJECT_ROOT / "ARCHITECTURE_TOPOLOGY.md"

    lines = [
        "# Ace 2.0 Academic Platform: Topological Architecture Graph",
        "",
        "> **Auto-generated by `tools/architect.py`**",
        "> This document maps all pillars, modules, routes, and database models automatically.",
        "",
        "```mermaid",
        "graph TD",
        "    ROOT[Ace 2.0 University Core] --> P1[Pillar 1: Academic Hub]",
        "    ROOT --> P2[Pillar 2: Dev Workspace]",
        "    ROOT --> P3[Pillar 3: Arena & Seminars]",
        "    ROOT --> P4[Pillar 4: Observability & Security]",
        "",
    ]

    for p_path, data in manifests:
        meta = data["metadata"]
        feature = meta.get("feature", meta.get("name", p_path.parent.name))
        domain = meta.get("domain", "shared")
        parent_node = "P1" if "academic" in domain else ("P2" if "workspace" in domain else ("P3" if "arena" in domain else "P4"))
        node_id = feature.replace("-", "_")
        lines.append(f"    {parent_node} --> {node_id}[\"{feature}\"]")

    lines.extend([
        "```",
        "",
        "## Feature Inventory",
        "",
        "| Domain / Pillar | Feature Name | Primary Role | Routes | Documented Tables |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])

    for p_path, data in manifests:
        meta = data["metadata"]
        domain = meta.get("domain", "N/A")
        feature = meta.get("feature", meta.get("name", p_path.parent.name))
        role = meta.get("role", "All")
        routes = meta.get("routes", [])
        route_str = "<br>".join([r.get("path", str(r)) if isinstance(r, dict) else str(r) for r in routes]) or "None"
        tables = ", ".join(meta.get("database_tables", [])) or "None"
        lines.append(f"| `{domain}` | **{feature}** | `{role}` | {route_str} | `{tables}` |")

    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n[OK] Topological architecture graph saved to {out_file.relative_to(PROJECT_ROOT)}.\n")


def main():
    parser = argparse.ArgumentParser(description="Architect: Platform Hierarchy & Feature Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("map", help="Display interactive tree of platform hierarchy")
    subparsers.add_parser("summary", help="Print summary counts of features, routes, and tables")
    subparsers.add_parser("verify", help="Check manifests for broken links and invalid schemas")
    subparsers.add_parser("graph", help="Generate ARCHITECTURE_TOPOLOGY.md with Mermaid diagrams")

    scaffold_p = subparsers.add_parser("scaffold", help="Scaffold a new modular feature")
    scaffold_p.add_argument("--pillar", required=True, choices=list(PILLARS.keys()), help="Target pillar")
    scaffold_p.add_argument("--name", required=True, help="Feature name (e.g. lab-workbooks)")
    scaffold_p.add_argument("--role", default="student", help="Target user role (admin/faculty/student)")
    scaffold_p.add_argument("--route-prefix", default="academic", help="Route prefix")

    args = parser.parse_args()

    if args.command == "map":
        cmd_map(args)
    elif args.command == "summary":
        cmd_summary(args)
    elif args.command == "verify":
        cmd_verify(args)
    elif args.command == "graph":
        cmd_graph(args)
    elif args.command == "scaffold":
        cmd_scaffold(args)


if __name__ == "__main__":
    main()
