from typing import List
from .node import Node
from .workload import Request


def round_robin(nodes: List[Node], i: int, r: Request) -> Node:
    return nodes[i % len(nodes)]


def least_queue(nodes: List[Node], i: int, r: Request) -> Node:
    return min(nodes, key=lambda n: n.estimated_queue_delay_us())
