from src.config.settings import get_settings
from src.logger.logger import get_logger
from typing import List, Optional, Dict
import uuid

# Initialize logger and settings
logger = get_logger(__file__)
settings = get_settings()

class Utterance:
    """
    Represents a single utterance in a conversation.

    Attributes:
        id (UUID): Unique identifier for the utterance.
        role (str): Role of the speaker (e.g., 'user', 'agent').
        content (str): The content of the utterance.
    """

    def __init__(self, role: str, content: str):
        """
        Initializes an Utterance instance.

        Args:
            role (str): The role of the speaker.
            content (str): The content of the utterance.
        """
        self.id = uuid.uuid4() 
        self.role = role
        self.content = content
        self.embedding = None 
        self.cluster_id = None 
    def __repr__(self):
        """
        Provides a string representation of the Utterance instance.

        Returns:
            str: String representation of the Utterance in the format 'Utterance(role: role, content: 'content')'.
        """
        return f"Utterance(role: {self.role}, content: '{self.content}')"

    def __str__(self):
        """
        Provides a user-friendly string representation of the Utterance instance.

        Returns:
            str: Friendly string representation with role and content.
        """
        return f"{self.role.capitalize()} says: '{self.content}'"


class Conversation:
    """
    Represents a conversation consisting of multiple utterances.

    Attributes:
        id (UUID): Unique identifier for the conversation.
        utterances (List[Utterance]): List of Utterance objects in the conversation.
        utterance_index (Dict[UUID, Utterance]): Dictionary for fast access to utterances by their unique ID.
    """

    def __init__(self, json_conversation: List[Dict[str, str]]):
        """
        Initializes a Conversation instance.

        Args:
            json_conversation (List[Dict[str, str]]): List of dictionaries with 'role' and 'content' keys, representing utterances.
        """
        self.id = uuid.uuid4()  # Unique identifier for each conversation
        self.utterances: List[Utterance] = [Utterance(**utterance) for utterance in json_conversation]
        self.utterance_index: Dict[uuid.UUID, Utterance] = {utterance.id: utterance for utterance in self.utterances}

    def add_utterance(self, role: str, content: str):
        """
        Adds an utterance to the conversation.

        Args:
            role (str): The role of the speaker for the new utterance.
            content (str): The content of the new utterance.
        """
        utterance = Utterance(role, content)
        self.utterances.append(utterance)
        self.utterance_index[utterance.id] = utterance

    def get_utterance_by_id(self, utterance_id: uuid.UUID) -> Optional[Utterance]:
        """
        Retrieves an utterance by its unique ID.

        Args:
            utterance_id (UUID): Unique identifier for the utterance.

        Returns:
            Optional[Utterance]: The Utterance object with the given ID, or None if not found.
        """
        return self.utterance_index.get(utterance_id)

    def __repr__(self):
        """
        Provides a string representation of the Conversation instance.

        Returns:
            str: String representation of the Conversation.
        """
        return f"Conversation(id={self.id}, utterances={self.utterances})"

    def __str__(self):
        """
        Provides a user-friendly string representation of the Conversation instance.

        Returns:
            str: Friendly string representation listing the conversation ID and all utterances.
        """
        utterances_str = "\n".join(str(utterance) for utterance in self.utterances)
        return f"Conversation {self.id}:\n{utterances_str}"


