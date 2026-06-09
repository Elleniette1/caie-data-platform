from pydantic import BaseModel, model_validator
from typing import Optional
import pandas as pd

weightings = pd.DataFrame()

class _OptionRow(BaseModel):
    subj_code: str
    session: str
    combination: list[str]
    option: Optional[str] = None
    max_mark: Optional[int] = None
    
    @model_validator(mode="after")
    def reconstruct(self):
        return self

class _PaperRow(BaseModel):
    subj_code: str
    session: str
    max_mark: int

class AlOptionRow(_OptionRow):
    a_star: Optional[int] = None
    a: int
    b: int
    c: int
    d: int
    e: int

class AlPaperRow(_PaperRow):
    a: int
    b: int
    c: int
    d: int
    e: int

class IgOptionRow(_OptionRow):
    a_star: Optional[int] = None
    a: Optional[int] = None
    b: Optional[int] = None
    c: int
    d: int
    e: int
    f: int
    g: int

class IgPaperRow(_PaperRow):
    a: Optional[int] = None
    b: Optional[int] = None
    c: int
    d: int
    e: int
    f: int
    g: int

class NtoOptionRow(_OptionRow):
    nine: Optional[int] = None
    eight: Optional[int] = None
    seven: Optional[int] = None
    six: int
    five: int
    four: int
    three: int
    two: int    
    one: int

class NtoPaperRow(_PaperRow):
    nine: Optional[int] = None
    eight: Optional[int] = None
    seven: Optional[int] = None
    six: int
    five: int
    four: int
    three: int
    two: int
    one: int