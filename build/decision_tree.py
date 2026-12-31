"""Machine Map — decision tree model for domain learning paths.

Each domain carries a nested decision tree in `build/domains.py`. A tree is a
nested node structure:

    {
        "id": "node-slug",
        "title": "Node title",
        "description": "What the learner does here.",
        "evidence": E["some_key"],          # path on disk, validated at build
        "hours": 3,                          # optional, estimated hours
        "difficulty": 2,                     # optional, 1-5
        "prereqs": ["parent-id"],            # optional, node ids that must be done
        "unlocks": ["child-id"],             # optional, node ids this opens
        "career": "career-slug",             # optional, only on leaf nodes
        "children": [ ... nested nodes ... ] # optional, branches
    }

A leaf node (no children) should carry a `career` outcome. A branch node
groups children but need not carry evidence itself.

Validation rules (enforced by `validate_trees`):
- every referenced prereq / unlocks id must exist in the same tree
- no circular dependencies through prereqs
- every leaf node carries a `career` outcome
- every node id is unique within its tree
"""

from content import E


def _collect(node, out):
    """Flatten a nested tree into a list of nodes."""
    out.append(node)
    for child in node.get("children", []) or []:
        _collect(child, out)


def validate_trees(domains):
    """Validate every domain's decision tree.

    Returns a list of error strings (empty when valid).
    """
    errors = []
    for dkey, d in domains.items():
        tree = d.get("decision_tree")
        if not tree:
            errors.append(f"{dkey}: missing decision_tree")
            continue

        nodes = []
        _collect(tree, nodes)

        ids = {n["id"] for n in nodes}
        if len(ids) != len(nodes):
            errors.append(f"{dkey}: duplicate node ids")

        # every node must have id and title
        for n in nodes:
            if not n.get("id"):
                errors.append(f"{dkey}: node missing id: {n.get('title')}")
            if not n.get("title"):
                errors.append(f"{dkey}: node {n.get('id')} missing title")

        # prereqs / unlocks must reference existing ids
        for n in nodes:
            for ref in (n.get("prereqs") or []) + (n.get("unlocks") or []):
                if ref not in ids:
                    errors.append(
                        f"{dkey}: node {n['id']} references unknown id {ref}"
                    )

        # circular dependency check through prereqs
        def has_cycle(nid, stack):
            node = next((x for x in nodes if x["id"] == nid), None)
            if not node:
                return False
            if nid in stack:
                return True
            stack = stack + [nid]
            for p in (node.get("prereqs") or []):
                if has_cycle(p, stack):
                    return True
            return False

        for n in nodes:
            if has_cycle(n["id"], []):
                errors.append(f"{dkey}: circular prerequisite at node {n['id']}")

        # every leaf carries a career outcome
        for n in nodes:
            if not n.get("children") and not n.get("career"):
                errors.append(
                    f"{dkey}: leaf node {n['id']} missing career outcome"
                )

        # evidence must exist on disk for nodes that carry a local path;
        # public URLs are allowed for vision and research path trees
        for n in nodes:
            if n.get("evidence"):
                import os
                ev = n["evidence"]
                if ev.startswith(("http://", "https://")):
                    continue
                if not os.path.exists(ev):
                    errors.append(
                        f"{dkey}: node {n['id']} evidence missing: {ev}"
                    )

    return errors


def tree_summary(domains):
    """Return a per-domain summary of the decision tree."""
    summary = {}
    for dkey, d in domains.items():
        tree = d.get("decision_tree")
        if not tree:
            summary[dkey] = None
            continue
        nodes = []
        _collect(tree, nodes)
        leaves = [n for n in nodes if not n.get("children")]
        summary[dkey] = {
            "nodes": len(nodes),
            "leaves": len(leaves),
            "careers": sorted({n.get("career") for n in leaves if n.get("career")}),
        }
    return summary
