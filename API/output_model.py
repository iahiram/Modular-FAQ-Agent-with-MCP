from pydantic import BaseModel
import datetime
class OutputModel(BaseModel):
    question: str
    answer: str
    session_id: str
    utc_time_stamp: datetime.datetime