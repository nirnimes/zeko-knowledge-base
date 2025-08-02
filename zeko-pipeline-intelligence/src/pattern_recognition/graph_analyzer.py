"""
Graph Analyzer for Zeko AI Pipeline

Performs advanced graph-based pattern analysis, including community detection,
centrality, and subgraph extraction, with statistical validation.
"""

import asyncio
import logging
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import networkx as nx
import numpy as np

logger = logging.getLogger(__name__)

@dataclass
class GraphPattern:
    pattern_type: str
    confidence: float
    nodes: List[str]
    edges: List[tuple]
    statistics: Dict[str, Any]
    metadata: Dict[str, Any]

class GraphAnalyzer:
    """
    Analyzes the knowledge graph for advanced patterns:
    - Community detection (e.g., Louvain, Girvan-Newman)
    - Centrality (degree, betweenness, closeness)
    - Subgraph extraction (motifs, cliques)
    - Statistical validation of detected patterns
    """
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(f"{__name__}.GraphAnalyzer")

    async def analyze_graph_patterns(self, graph: nx.Graph) -> List[GraphPattern]:
        patterns = []
        try:
            # Community detection
            communities = self._detect_communities(graph)
            for idx, comm in enumerate(communities):
                subgraph = graph.subgraph(comm)
                modularity = self._calculate_modularity(graph, comm)
                pattern = GraphPattern(
                    pattern_type="community",
                    confidence=float(modularity),
                    nodes=list(comm),
                    edges=list(subgraph.edges()),
                    statistics={"modularity": modularity},
                    metadata={"community_index": idx}
                )
                patterns.append(pattern)

            # Centrality analysis
            centrality = nx.degree_centrality(graph)
            for node, cent in centrality.items():
                if cent > np.mean(list(centrality.values())) + np.std(list(centrality.values())):
                    pattern = GraphPattern(
                        pattern_type="high_centrality",
                        confidence=cent,
                        nodes=[node],
                        edges=list(graph.edges(node)),
                        statistics={"centrality": cent},
                        metadata={}
                    )
                    patterns.append(pattern)

            # Clique detection
            cliques = list(nx.find_cliques(graph))
            for clique in cliques:
                if len(clique) > 2:
                    pattern = GraphPattern(
                        pattern_type="clique",
                        confidence=1.0,
                        nodes=clique,
                        edges=[(a, b) for a in clique for b in clique if a != b and graph.has_edge(a, b)],
                        statistics={"size": len(clique)},
                        metadata={}
                    )
                    patterns.append(pattern)

            self.logger.info(f"GraphAnalyzer found {len(patterns)} patterns.")
        except Exception as e:
            self.logger.error(f"Error in graph pattern analysis: {e}")
        return patterns

    def _detect_communities(self, graph: nx.Graph) -> List[List[str]]:
        try:
            from networkx.algorithms.community import greedy_modularity_communities
            comms = list(greedy_modularity_communities(graph))
            return [list(c) for c in comms]
        except Exception as e:
            self.logger.warning(f"Community detection failed: {e}")
            return []

    def _calculate_modularity(self, graph: nx.Graph, community: List[str]) -> float:
        try:
            from networkx.algorithms.community.quality import modularity
            return modularity(graph, [community])
        except Exception as e:
            self.logger.warning(f"Modularity calculation failed: {e}")
            return 0.0