SCHEMA = {
    "worksAt": ({"Person"}, {"Organization"}),
    "locatedIn": ({"Organization"}, {"Location"}),
    "mentions": ({"Article"}, {"Person", "Organization", "Location"}),
}


class KnowledgeGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = []

    def add_node(self, node_id, label, **props):
        existing = self.nodes.get(node_id)
        if existing and existing["label"] != label:
            raise ValueError(f"Node {node_id!r} already exists with label {existing['label']!r}")
        if existing:
            existing["props"].update(props)
        else:
            self.nodes[node_id] = {"id": node_id, "label": label, "props": props}

    def add_edge(self, source, relation, target, **props):
        if source not in self.nodes or target not in self.nodes:
            raise ValueError(f"Unknown node in edge: {source} -> {target}")
        if relation not in SCHEMA:
            raise ValueError(f"Unknown relation: {relation!r}")

        allowed_src, allowed_dst = SCHEMA[relation]
        src_label = self.nodes[source]["label"]
        dst_label = self.nodes[target]["label"]
        if src_label not in allowed_src or dst_label not in allowed_dst:
            raise ValueError(f"Invalid edge {src_label} --{relation}--> {dst_label}")

        edge = (source, relation, target, props)
        if edge not in self.edges:
            self.edges.append(edge)

    def node_name(self, node_id):
        node = self.nodes[node_id]
        return node["props"].get("name") or node["props"].get("title") or node_id

    def _find_ids(self, label, name):
        target = name.strip().casefold()
        if not target:
            return set()
        return {
            nid for nid, node in self.nodes.items()
            if node["label"] == label and self.node_name(nid).casefold() == target
        }

    def format_edges(self):
        lines = []
        for src, rel, dst, props in self.edges:
            src_name = self.node_name(src)
            dst_name = f"{self.node_name(dst)} ({self.nodes[dst]['label']})"
            attrs = ", ".join(f"{k}={v}" for k, v in props.items())
            rel_label = f"{rel} [{attrs}]" if attrs else rel
            lines.append(f"{src_name} -- {rel_label} -> {dst_name}")
        return lines

    def people(self):
        return sorted(
            self.node_name(nid)
            for nid, node in self.nodes.items()
            if node["label"] == "Person"
        )

    def orgs_co_mentioned_with(self, person_name):
        person_ids = self._find_ids("Person", person_name)
        if not person_ids:
            return []

        article_ids = {
            src for src, rel, dst, _ in self.edges
            if rel == "mentions" and dst in person_ids and self.nodes[src]["label"] == "Article"
        }
        return sorted({
            self.node_name(dst)
            for src, rel, dst, _ in self.edges
            if rel == "mentions" and src in article_ids and self.nodes[dst]["label"] == "Organization"
        })

    def companies_in(self, location_name):
        location_ids = self._find_ids("Location", location_name)
        if not location_ids:
            return []

        return sorted({
            self.node_name(src)
            for src, rel, dst, _ in self.edges
            if rel == "locatedIn" and dst in location_ids and self.nodes[src]["label"] == "Organization"
        })


def build_sample_graph():
    graph = KnowledgeGraph()

    graph.add_node("article-1", "Article", title="Article 1")
    graph.add_node("article-2", "Article", title="Article 2")
    graph.add_node("article-3", "Article", title="Article 3")

    graph.add_node("maria", "Person", name="Maria Gomez")
    graph.add_node("priya", "Person", name="Priya Nair")

    graph.add_node("northwind", "Organization", name="Northwind Logistics")
    graph.add_node("apex", "Organization", name="Apex Freight")
    graph.add_node("harborline", "Organization", name="Harborline Freight")

    graph.add_node("denver", "Location", name="Denver")
    graph.add_node("seattle", "Location", name="Seattle")

    graph.add_edge("article-1", "mentions", "maria")
    graph.add_edge("article-1", "mentions", "northwind")
    graph.add_edge("article-1", "mentions", "denver")

    graph.add_edge("article-2", "mentions", "maria")
    graph.add_edge("article-2", "mentions", "northwind")
    graph.add_edge("article-2", "mentions", "apex")

    graph.add_edge("article-3", "mentions", "priya")
    graph.add_edge("article-3", "mentions", "harborline")
    graph.add_edge("article-3", "mentions", "seattle")

    graph.add_edge("maria", "worksAt", "northwind", role="CEO")
    graph.add_edge("northwind", "locatedIn", "denver")
    graph.add_edge("priya", "worksAt", "harborline", role="VP Operations")
    graph.add_edge("harborline", "locatedIn", "seattle")

    return graph
