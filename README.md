# Triton Distributed Inference SLA Simulator

A **Triton-inspired** simulation suite that demonstrates how distributed inference systems
meet (or violate) strict **p95/p99 latency SLAs** under high concurrency.

This project models focuses on **system-level inference behavior** - batching, queueing, routing, and tail latency - rather than hardware specific optimizations, so the insights generalize to real Triton deployments on GPUs and Kubernetes.

---

## What this demonstrates

This simulator highlights core behaviors observed in real-world GenAI inference serving stacks such as NVIDIA Triton:

- Dynamic batching improves throughput but directly sets the p99 latency floor 
- Queuing delay dominates latency under light to moderate oad
- Load-aware routing improces median latency before affectingn tail latency
- Tail latency diverges only once decode variance or saturation emerges

The goal is to build intuition for why inference SLAs fail at scale, not to replicate kernel- or hardware-level optimizations. 

---

## What is modeled

The simulator explicitly models:
- **Per-node request queues**
- **Dynamic batching** (max batch size + batching window)
- **Multiple model instances** per node
- **Cluster-level routing** (round-robin vs least-queue)
- **Latency metrics** (p50 / p95 / p99) and queue delay

---

## Mapping to Triton concepts

| Simulator concept | Triton equivalent |
|------------------|------------------|
| Batch window (µs) | `max_queue_delay_microseconds` |
| Max batch size | `max_batch_size` |
| Model instances | `instance_group` |
| Node-level queue | Per-replica request queue |
| Least-queue routing | Load-aware request routing |
| p50 / p95 / p99 | Inference SLA metrics |

## Quickstart

```bash
pip install -r requirements.txt

# Single-node batching vs SLA behavior
python -m experiments.run_single_node

# Routing strategy comparison under bursty load
python -m experiments.run_routing_comparison

# Horizontal scaling vs tail latency
python -m experiments.run_scale_nodes

