from simulator.workload import bursty_arrivals
from simulator.cluster import Cluster, ClusterConfig
from simulator.node import NodeConfig
from simulator.routing import round_robin, least_queue
from simulator.plotting import ensure_outputs_dir, plot_latency_curve

OUTPUTS = "outputs"


def main():
    ensure_outputs_dir(OUTPUTS)

    base_node = NodeConfig(
        node_id=0,
        num_instances=2,
        max_batch_size=8,
        batch_window_us=2000.0,
        base_overhead_us=50.0,
        per_item_us=120.0,
        parallelism=8,
    )

    reqs = bursty_arrivals(reqs_per_second=400, duration_s=6.0, burst_every_s=1.0, burst_multiplier=4.0, seed=7)

    results = []

    for policy_name, router in [("round_robin", round_robin), ("least_queue", least_queue)]:
        cfg = ClusterConfig(num_nodes=3, node_cfg=base_node, router=router)
        cluster = Cluster(cfg)
        cluster.route_requests(reqs)
        summary = cluster.run()
        summary["policy"] = policy_name
        results.append(summary)

    for r in results:
        print("\n=== Routing Policy:", r["policy"], "===")
        for k in ["num_nodes", "num_requests", "avg_latency_ms", "p50_ms", "p95_ms", "p99_ms", "avg_queue_ms"]:
            print(f"{k:14s}: {r[k]:.3f}")

    # quick bar-ish plot via line plot with x as policy index
    plot_latency_curve(
        results=[{**r, "policy_idx": i} for i, r in enumerate(results)],
        x_key="policy_idx",
        outpath=f"{OUTPUTS}/routing_policy_latency.png",
        title="Routing policy impact on latency (bursty workload)",
    )
    print(f"\nSaved: {OUTPUTS}/routing_policy_latency.png")


if __name__ == "__main__":
    main()
