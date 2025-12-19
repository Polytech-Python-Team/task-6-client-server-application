from pydantic import BaseModel
from typing import List, Literal


class FunctionSignature(BaseModel):
    input_params: List[str]
    param_names: List[str]
    output_type: Literal["int", "float", "str", "bool"]


class FunctionMetadata(BaseModel):
    name: str
    signature: FunctionSignature
    description: str


class FunctionCreate(BaseModel):
    metadata: FunctionMetadata
    code: str


class FunctionResponse(FunctionCreate):
    id: str


class FunctionExecuteRequest(BaseModel):
    input_values: dict
    param_values: dict


class FunctionExecuteResponse(BaseModel):
    result: float | int | str | bool
    execution_time_ms: float
