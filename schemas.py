from pydantic import BaseModel
from typing import Optional


class AdminRegister(BaseModel):
    username: str
    email:    str
    password: str


class InstanceCreate(BaseModel):
    name:        str
    type:        str
    region:      str
    cpu:         float
    ram_gb:      float
    cost_per_hr: float
    status:      Optional[str] = "running"
    uptime_hrs:  Optional[float] = 0.0


class InstanceUpdate(BaseModel):
    name:        Optional[str]   = None
    type:        Optional[str]   = None
    region:      Optional[str]   = None
    cpu:         Optional[float] = None
    ram_gb:      Optional[float] = None
    cost_per_hr: Optional[float] = None
    status:      Optional[str]   = None
    uptime_hrs:  Optional[float] = None
    
