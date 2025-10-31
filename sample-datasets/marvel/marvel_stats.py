"""
Usage:
  python marvel_stats.py path/to/marvel-network.graphml --top 10
If no path is given, it will try 'marvel-network.graphml' in the current folder.
"""
import argparse, sys
from pathlib import Path
import networkx as nx

def top_n(d, k=10):
    return sorted(d.items(), key=lambda x: (-x[1], x[0]))[:k]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("graphml", nargs="?", default="marvel-network.graphml",
                   help="Path to the GraphML file (default: ./marvel-network.graphml)")
    p.add_argument("--top", type=int, default=5, help="How many top nodes to list (default: 5)")
    args = p.parse_args()

    gpath = Path(args.graphml)
    if not gpath.exists():
        sys.exit(f"ERROR: GraphML not found at {gpath.resolve()}")

    # Read and simplify to a simple undirected graph
    Graw = nx.read_graphml(gpath)
    G = nx.Graph()
    G.add_nodes_from(Graw.nodes(data=True))
    for u, v, data in Graw.edges(data=True):
        if u != v:
            G.add_edge(u, v, **data)

    print("=== Basic Statistics ===")
    print(f"Nodes: {G.number_of_nodes()}")
    print(f"Edges: {G.number_of_edges()}")
    print(f"Density: {nx.density(G):.6f}")
    print(f"Connected: {nx.is_connected(G)}")

    # Degree (interactions)
    degree = dict(G.degree())
    top_degree = top_n(degree, args.top)
    print("\n=== Top by Degree (most interactions) ===")
    for i,(n,val) in enumerate(top_degree,1):
        print(f"{i}. {n}: {val}")

    # Use whole graph for centralities; (works here because graph is connected)
    print("\n=== Centralities (popularity/influence) ===")
    deg_cent = nx.degree_centrality(G)
    print("\nTop Degree Centrality:")
    for i,(n,val) in enumerate(top_n(deg_cent, args.top),1):
        print(f"{i}. {n}: {val:.6f}")

    close = nx.closeness_centrality(G)
    print("\nTop Closeness Centrality:")
    for i,(n,val) in enumerate(top_n(close, args.top),1):
        print(f"{i}. {n}: {val:.6f}")

    bet = nx.betweenness_centrality(G, normalized=True)
    print("\nTop Betweenness Centrality:")
    for i,(n,val) in enumerate(top_n(bet, args.top),1):
        print(f"{i}. {n}: {val:.6f}")

    pr = nx.pagerank(G, alpha=0.85)
    print("\nTop PageRank:")
    for i,(n,val) in enumerate(top_n(pr, args.top),1):
        print(f"{i}. {n}: {val:.6f}")

    # Optional: Eigenvector (can be slow on some graphs; increase max_iter if needed)
    try:
        eig = nx.eigenvector_centrality(G, max_iter=1000, tol=1e-6)
        print("\nTop Eigenvector Centrality:")
        for i,(n,val) in enumerate(top_n(eig, args.top),1):
            print(f"{i}. {n}: {val:.6f}")
    except nx.NetworkXException as e:
        print(f"\n[Eigenvector centrality skipped: {e}]")

if __name__ == "__main__":
    main()
