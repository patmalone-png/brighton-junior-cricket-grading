"""Self-contained conservative V4.0 scoring model (compatible with pipeline)."""
from dataclasses import dataclass
from enum import Enum

class Call(str,Enum):
    LEGAL='LEGAL'
    NO_BALL='NO_BALL'
    WIDE='WIDE'

class Contact(str,Enum):
    NONE='NONE'
    BAT='BAT'
    BODY='BODY'
    UNKNOWN='UNKNOWN'

@dataclass(frozen=True)
class Delivery:
    match_id:str
    innings_id:str
    event_sequence:int
    ball_label:str
    call:Call
    contact:Contact
    batter_runs:int=0
    wide_extras:int=0
    no_ball_extras:int=0
    confidence:str='PROVISIONAL'

    @property
    def total_runs(self):
        return self.batter_runs+self.wide_extras+self.no_ball_extras

    @property
    def legal_delivery(self):
        return self.call==Call.LEGAL

    def validate(self):
        errors=[]
        if any(type(x)!=int or x<0 for x in (self.batter_runs,self.wide_extras,self.no_ball_extras)):
            errors.append('negative or non-integer runs')
        if self.call==Call.LEGAL and (self.wide_extras or self.no_ball_extras):
            errors.append('legal ball with illegal extras')
        if self.call==Call.WIDE and (self.wide_extras<1 or self.batter_runs or self.no_ball_extras):
            errors.append('invalid wide allocation')
        if self.call==Call.NO_BALL and (self.no_ball_extras!=1 or self.wide_extras):
            errors.append('invalid no-ball allocation')
        if self.batter_runs and self.contact!=Contact.BAT:
            errors.append('batting runs without bat contact')
        return errors
