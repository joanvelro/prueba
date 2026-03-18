from pydantic import BaseModel, Field


class Node(BaseModel):
    """Define the Node class."""
    node_name: str
    node_type: str
    node_processing_time: float = Field(default_factory=float)
    node_capacity: float = Field(default_factory=float)
