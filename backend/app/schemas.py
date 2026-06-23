from typing import Any

from pydantic import BaseModel


class StepsRequest(BaseModel):
    input: Any
