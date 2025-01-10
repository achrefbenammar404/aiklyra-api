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

