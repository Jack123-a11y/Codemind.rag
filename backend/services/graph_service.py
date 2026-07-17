import ast
import os
import networkx as nx


def build_module_map(repo_path):
    """
    Maps a dotted module path (e.g. 'app.services.db') to its file path,
    so an import statement like `import app.services.db` can be resolved
    back to an actual file in the repo.
    """
    module_map = {}

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d != ".git"]

        for filename in files:
            if not filename.endswith(".py"):
                continue

            full_path = os.path.join(root, filename)
            rel_path = os.path.relpath(full_path, repo_path).replace("\\", "/")

            module_parts = rel_path[:-3].split("/")
            if module_parts[-1] == "__init__":
                module_parts = module_parts[:-1]
            dotted = ".".join(module_parts)

            module_map[dotted] = rel_path

    return module_map


def resolve_relative_import(importing_file, level, module):
    """
    Handles `from . import x` / `from .. import x` style imports, which
    are relative to the importing file's own package, not the repo root.
    """
    parts = importing_file.replace("\\", "/").split("/")
    package_parts = parts[:-1]

    if level > 1:
        package_parts = package_parts[: len(package_parts) - (level - 1)]

    if module:
        return ".".join(package_parts + module.split("."))
    return ".".join(package_parts)


def build_import_graph(repo_path):
    """
    Returns a networkx DiGraph where an edge A -> B means "file A imports
    something from file B". Only intra-repo imports are captured -
    external library imports (requests, os, numpy, etc.) are intentionally
    ignored since they're not part of this codebase's own architecture.
    """
    module_map = build_module_map(repo_path)
    graph = nx.DiGraph()

    for rel_path in module_map.values():
        graph.add_node(rel_path)

    for dotted, rel_path in module_map.items():
        full_path = os.path.join(repo_path, rel_path)

        with open(full_path, "r", encoding="utf-8") as f:
            try:
                tree = ast.parse(f.read())
            except SyntaxError:
                continue

        for node in ast.walk(tree):
            imported_modules = []

            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported_modules.append(alias.name)

            elif isinstance(node, ast.ImportFrom):
                if node.level and node.level > 0:
                    resolved = resolve_relative_import(rel_path, node.level, node.module)
                    imported_modules.append(resolved)
                elif node.module:
                    imported_modules.append(node.module)

            for imported in imported_modules:
                target = module_map.get(imported)

                if not target:
                    # e.g. "app.services" imported but only "app.services.db"
                    # exists as an actual file - match by prefix
                    for candidate_dotted, candidate_path in module_map.items():
                        if candidate_dotted.startswith(imported + "."):
                            target = candidate_path
                            break

                if target and target != rel_path:
                    graph.add_edge(rel_path, target)

    return graph


def graph_to_dict(graph):
    """Serializes the graph into plain JSON - nodes and edges lists."""
    return {
        "nodes": list(graph.nodes),
        "edges": [{"from": a, "to": b} for a, b in graph.edges],
    }


def graph_to_mermaid(graph, max_edges=40):
    """
    Converts the graph into Mermaid flowchart syntax - text that tools
    like the Mermaid Live Editor, GitHub markdown, or a frontend Mermaid
    component can render directly as a diagram.

    max_edges caps output for large repos - a 600-file dependency graph
    renders as an unreadable hairball, so this keeps it to the first N
    edges as a representative sample rather than everything at once.
    """
    lines = ["flowchart TD"]

    def safe_id(path):
        # Mermaid node ids can't contain slashes, dots, or dashes safely
        return path.replace("/", "_").replace(".", "_").replace("-", "_")

    edges = list(graph.edges)[:max_edges]

    for a, b in edges:
        lines.append(f'    {safe_id(a)}["{a}"] --> {safe_id(b)}["{b}"]')

    return "\n".join(lines)


def summarize_graph_as_text(graph, max_files=30):
    """
    Turns the graph into plain-English-ish text suitable for feeding to
    an LLM as context - not for rendering, for reading. Grouped by file
    so the model sees "this file depends on these files" as one block,
    instead of a flat, harder-to-parse edge list.
    """
    lines = []
    for node in list(graph.nodes)[:max_files]:
        dependencies = list(graph.successors(node))
        if dependencies:
            lines.append(f"{node} depends on: {', '.join(dependencies)}")
        else:
            lines.append(f"{node} has no internal dependencies")
    return "\n".join(lines)
