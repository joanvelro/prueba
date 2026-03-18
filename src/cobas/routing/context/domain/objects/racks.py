from pydantic import BaseModel


class Rack(BaseModel):
    """Define the Rack class."""
    rack_name: str
    rack_checkpoints: str
