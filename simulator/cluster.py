from dataclasses import dataclass, field
from typing import Callable, List, Dict
from .node import Node, NodeConfig
from .workload import Request
from .metrics import summarize_requests


@dataclass
class ClusterConfig:
    num_nodes: int = 2
    node_cfg: NodeConfig = field(
        default_factory=lambda: NodeConfig(node_id=0)
    )
    router: Callable = None

class Cluster:
    def __init__(self, cfg: ClusterConfig):
        self.cfg = cfg
        self.nodes: List[Node] = []
        for nid in range(cfg.num_nodes):
            node_cfg = NodeConfig(**{**cfg.node_cfg.__dict__, "node_id": nid})
            self.nodes.append(Node(node_cfg))

    def route_requests(self, reqs: List[Request]):
        for i, r in enumerate(reqs):
            node = self.cfg.router(self.nodes, i, r)
            node.enqueue(r)

    def run(self) -> Dict[str, float]:
        for n in self.nodes:
            n.process()

        all_reqs: List[Request] = []
        for n in self.nodes:
            all_reqs.extend(n.queue)

        summary = summarize_requests(all_reqs)
        summary["num_nodes"] = float(len(self.nodes))
        return summary

    def all_requests(self) -> List[Request]:
        out: List[Request] = []
        for n in self.nodes:
            out.extend(n.queue)
        return out
