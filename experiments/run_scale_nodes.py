from simulator.workload import poisson_arrivals
from simulator.cluster import Cluster, ClusterConfig
from simulator.node import NodeConfig
from simulator.routing import least_queue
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

    results = []
    for n_nodes in [1, 2, 3, 4]:
        reqs = poisson_arrivals(reqs_per_second=320, duration_s=5.0, seed=10)
        cfg = ClusterConfig(num_nodes=n_nodes, node_cfg=base_node, router=least_queue)
        cluster = Cluster(cfg)
        cluster.route_requests(reqs)
        summary = cluster.run()
        summary["nodes"] = float(n_nodes)
        results.append(summary)

    for r in results:
        print(f"\nNodes={int(r['nodes'])}")
        for k in ["num_requests", "avg_latency_ms", "p50_ms", "p95_ms", "p99_ms", "avg_queue_ms"]:
            print(f"{k:14s}: {r[k]:.3f}")

    plot_latency_curve(
        results=[{**r, "nodes": r["nodes"]} for r in results],
        x_key="nodes",
        outpath=f"{OUTPUTS}/scale_nodes_latency.png",
        title="Scaling nodes vs tail latency (least-queue routing)",
    )
    print(f"\nSaved: {OUTPUTS}/scale_nodes_latency.png")


if __name__ == "__main__":
    main()
