from src.services.graph_builder.convset_handler import ConvSetHandler
from src.logger.logger import get_logger 
from typing import Dict, List, Tuple
from pyvis.network import Network
import plotly.graph_objects as go
import networkx as nx
import numpy as np
import json 

logger = get_logger(__file__)


class GraphManager:
    def __init__(self, 
        input_data_manager : ConvSetHandler = None ,
        top_k: int = 1 ,
        min_weight : float = 0.1 ): 
        """
        Initializes a GraphManager instance for managing directed graphs based on transition matrices.

        Args:
            transition_matrix (np.ndarray): Matrix representing transition weights between clusters.
            intent_by_cluster (Dict[str, str]): Mapping from cluster indices to their intent labels.
            min_weight (float, optional): Minimum edge weight threshold for edge inclusion. Defaults to 0.
            top_k (int, optional): Maximum number of edges to keep per node based on weight. Defaults to 5.
        """
        self.input_data_manager = input_data_manager
        self.transition_matrix = None 
        self.intent_by_cluster = input_data_manager.intent_by_cluster_id
        self.min_weight = min_weight
        self.top_k = top_k

    async def remove_weakest_edge_in_cycles(self, G: nx.DiGraph) -> nx.DiGraph:
        """
        Detects and removes the weakest edge in each cycle within a directed graph.

        Args:
            G (nx.DiGraph): Directed graph from which to remove weakest edges in cycles.

        Returns:
            nx.DiGraph: Graph with weakest edges in cycles removed.
        """
        try:
            cycles = list(nx.simple_cycles(G))
        except nx.NetworkXNoCycle:
            cycles = []

        while cycles:
            for cycle in cycles:
                edges_in_cycle = [(cycle[i], cycle[(i + 1) % len(cycle)]) for i in range(len(cycle))]
                valid_edges = [edge for edge in edges_in_cycle if G.has_edge(*edge)]

                if valid_edges:
                    weakest_edge = min(valid_edges, key=lambda edge: G.edges[edge]['weight'])
                    G.remove_edge(*weakest_edge)
            try:
                cycles = list(nx.simple_cycles(G))
            except nx.NetworkXNoCycle:
                cycles = []

        return G

    async def reconnect_subgraphs(self, G: nx.DiGraph) -> nx.DiGraph:
        """
        Reconnects detached subgraphs in the directed graph to the main subgraph using the strongest transition.

        Args:
            G (nx.DiGraph): Directed graph with potentially detached subgraphs.

        Returns:
            nx.DiGraph: Graph with subgraphs reconnected to the main graph.
        """
        subgraphs = list(nx.weakly_connected_components(G))

        if len(subgraphs) <= 1:
            return G

        main_subgraph = max(subgraphs, key=len)

        for subgraph in subgraphs:
            if subgraph == main_subgraph:
                continue

            max_weight = -np.inf
            best_edge = None

            for node in subgraph:
                for main_node in main_subgraph:
                    node_idx = list(self.intent_by_cluster.keys())[list(self.intent_by_cluster.values()).index(node)]
                    main_node_idx = list(self.intent_by_cluster.keys())[list(self.intent_by_cluster.values()).index(main_node)]

                    weight = self.transition_matrix[int(node_idx), int(main_node_idx)]

                    if weight > max_weight:
                        max_weight = weight
                        best_edge = (node, main_node)

            if best_edge:
                G.add_edge(*best_edge, weight=max_weight)

        return G

    async def create_graph_filter_and_reconnect(
        self, 
    ) -> nx.DiGraph:
        """
        Creates a directed graph from a transition matrix, filters edges, and reconnects subgraphs.
        
        Args:
            transition_matrix (np.ndarray): Matrix of transition weights between clusters.
            intent_by_cluster (Dict[str, str]): Mapping of cluster indices to intents.
            min_weight (float, optional): Threshold for edge inclusion based on weight. Defaults to 0.
            top_k (int, optional): Maximum number of edges to retain per node by weight. Defaults to 5.

        Returns:
            nx.DiGraph: Filtered and reconnected directed graph.
        """
        # Initialize the directed graph
        G = nx.DiGraph()

        # First, add all the nodes (intents) to the graph
        for intent in self.intent_by_cluster.values():
            G.add_node(intent)

        # Then, add edges based on transition matrix and intent mapping
        for i, from_intent in self.intent_by_cluster.items():
            weights = self.transition_matrix[int(i)]
            for j, weight in enumerate(weights):
                if weight >= self.min_weight and int(i) != int(j):
                    to_intent = self.intent_by_cluster[int(j)]
                    G.add_edge(from_intent, to_intent, weight=weight)

        # Process incoming edges to filter them by top_k
        incoming_edges = {}
        for u, v, data in G.edges(data=True):
            if v not in incoming_edges:
                incoming_edges[v] = []
            incoming_edges[v].append((u, data['weight']))

        # Sort and keep only top_k edges per node
        for v, edges in incoming_edges.items():
            edges.sort(key=lambda x: x[1], reverse=True)
            top_edges = edges[:self.top_k]
            G.remove_edges_from([(u, v) for u, _ in edges])  # Remove old edges
            for u, weight in top_edges:
                G.add_edge(u, v, weight=weight)  # Add the top edges

        # Remove the weakest edges in cycles and reconnect subgraphs
        G = await self.remove_weakest_edge_in_cycles(G)
        G = await self.reconnect_subgraphs(G)

        return G

    async def calculate_transition_matrix(self):
        """
        Calculates the transition matrix based on transitions between cluster IDs in conversations.

        Returns:
            np.ndarray: Transition matrix where entry (i, j) represents the probability
                        of moving from cluster i to cluster j.
        """
        # Initialize a transition count matrix with zeros
        num_clusters = len(self.intent_by_cluster)
        transition_counts = np.zeros((num_clusters, num_clusters), dtype=np.float32)

        # Populate the transition count matrix based on InputDataManager's conversation data
        for conversation in self.input_data_manager.conversations:
            utterances = [utt for utt in conversation.utterances if utt.cluster_id is not None]
            for i in range(len(utterances) - 1):
                from_cluster = utterances[i].cluster_id
                to_cluster = utterances[i + 1].cluster_id
                transition_counts[from_cluster, to_cluster] += 1

        # Convert counts to probabilities to get the transition matrix
        transition_matrix = np.zeros_like(transition_counts)
        for i in range(num_clusters):
            row_sum = transition_counts[i].sum()
            if row_sum > 0:
                transition_matrix[i] = transition_counts[i] / row_sum

        self.transition_matrix = transition_matrix
        return transition_matrix

    async def extract_transition_matrix_and_intent_map(self, G: nx.DiGraph) -> Tuple[np.ndarray, Dict[int, str]]:
        """
        Extracts the transition matrix and the cluster_id to intent dictionary from the directed graph.

        Args:
            G (nx.DiGraph): The directed graph representing transitions between clusters.

        Returns:
            Tuple[np.ndarray, Dict[int, str]]: Transition matrix (numpy array) and cluster_id to intent dictionary.
        """
        num_nodes = len(self.intent_by_cluster.keys())
        logger.debug(f"Number of nodes is : {num_nodes}")
        logger.debug(f"cluster id to intent : {self.intent_by_cluster}")
        transition_matrix = np.zeros((num_nodes, num_nodes), dtype=np.float32)
        
        intent_to_cluster_id = {intent:int(cluster_id) for cluster_id, intent in self.intent_by_cluster.items()}
        
        for u, v, data in G.edges(data=True):
            weight = data.get('weight', 0)  #
            from_cluster = intent_to_cluster_id[u]
            to_cluster = intent_to_cluster_id[v]
            transition_matrix[from_cluster, to_cluster] += weight
        logger.debug(f"Transition Matrix:\n{transition_matrix}")
        logger.debug(f"intent_by_cluster : {json.dumps(self.intent_by_cluster , indent=4)}")
        return {
            "transition_matrix" : transition_matrix.tolist(),
            "intent_by_cluster" : self.intent_by_cluster
        }