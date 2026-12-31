"""V3.6 structured cricket scoring events. Source values must be verified before use.

This is a domain model and validation layer, NOT a Play Cricket text parser.
"""
from dataclasses import dataclass, asdict
from enum import Enum
from typing import Optional

class Call(str, Enum):
    LEGAL = 'LEGAL'
    NO_BALL = 'NO_BALL'
    WIDE = 'WIDE'

class Contact(str, Enum):
    BAT = 'BAT'
    NONE = 'NONE'
    BODY = 'BODY'
    UNKNOWN = 'UNKNOWN'

class Dismissal(str, Enum):
    BOWLED='BOWLED'
    CAUGHT='CAUGHT'
    LBW='LBW'
    STUMPED='STUMPED'
    RUN_OUT='RUN_OUT'
    HIT_WICKET='HIT_WICKET'
    HIT_BALL_TWICE='HIT_BALL_TWICE'
    OBSTRUCTING_FIELD='OBSTRUCTING_FIELD'

BOWLER_WICKETS = {Dismissal.BOWLED, Dismissal.CAUGHT, Dismissal.LBW,
                  Dismissal.STUMPED, Dismissal.HIT_WICKET}
NO_BALL_DISMISSALS = {Dismissal.RUN_OUT, Dismissal.HIT_BALL_TWICE,
                      Dismissal.OBSTRUCTING_FIELD}
WIDE_DISMISSALS = {Dismissal.RUN_OUT, Dismissal.STUMPED,
                   Dismissal.HIT_WICKET, Dismissal.OBSTRUCTING_FIELD}

@dataclass(frozen=True)
class Delivery:
    match_id: str
    innings_id: str
    event_sequence: int
    ball_label: str
    call: Call
    contact: Contact
    batter_runs: int = 0
    byes: int = 0
    leg_byes: int = 0
    wide_extras: int = 0
    no_ball_extras: int = 0
    other_penalties: int = 0
    dismissal: Optional[Dismissal] = None
    dismissed_player_id: Optional[str] = None
    bowler_id: Optional[str] = None
    striker_id: Optional[str] = None
    source_description: Optional[str] = None
    confidence: str = 'VERIFIED'

    @property
    def total_runs(self):
        return sum((self.batter_runs, self.byes, self.leg_byes,
                    self.wide_extras, self.no_ball_extras, self.other_penalties))

    @property
    def legal_delivery(self):
        return self.call == Call.LEGAL

    @property
    def bowler_wicket(self):
        return self.dismissal in BOWLER_WICKETS

    @property
    def bowler_runs_conceded(self):
        return self.batter_runs + self.wide_extras + self.no_ball_extras

    def validate(self):
        errors=[]
        for field in ('batter_runs','byes','leg_byes','wide_extras','no_ball_extras','other_penalties'):
            val=getattr(self,field)
            if type(val) is not int or val < 0:
                errors.append(f'{field} must be a nonnegative integer')
        if self.event_sequence < 1:
            errors.append('event_sequence must be positive')
        if not self.match_id or not self.innings_id or not self.ball_label:
            errors.append('match_id, innings_id and ball_label required')
        if self.call == Call.LEGAL:
            if self.wide_extras or self.no_ball_extras:
                errors.append('legal delivery cannot contain wide/no-ball extras')
        elif self.call == Call.WIDE:
            if self.wide_extras < 1:
                errors.append('wide must have at least one wide extra')
            if self.no_ball_extras or self.batter_runs or self.byes or self.leg_byes:
                errors.append('wide runs must all be recorded as wide extras (except separate penalties)')
            if self.contact in (Contact.BAT,Contact.BODY):
                errors.append('wide cannot have bat/body contact')
            if self.dismissal and self.dismissal not in WIDE_DISMISSALS:
                errors.append('dismissal not permitted from a wide')
        elif self.call == Call.NO_BALL:
            if self.no_ball_extras != 1:
                errors.append('no-ball penalty must be exactly one; additional non-bat runs are byes/leg-byes')
            if self.wide_extras:
                errors.append('no-ball overrides wide')
            if self.dismissal and self.dismissal not in NO_BALL_DISMISSALS:
                errors.append('dismissal not permitted from a no-ball')
        else:
            errors.append('unknown delivery call')
        if self.batter_runs and self.contact != Contact.BAT:
            errors.append('batter runs require bat contact')
        if (self.byes or self.leg_byes) and self.batter_runs:
            errors.append('cannot simultaneously credit ordinary byes/leg-byes and batter runs')
        if self.byes and self.leg_byes:
            errors.append('cannot credit byes and leg-byes on same delivery')
        if self.byes and self.contact != Contact.NONE:
            errors.append('byes require no bat/body contact')
        if self.leg_byes and self.contact != Contact.BODY:
            errors.append('leg-byes require body contact')
        if self.dismissal and not self.dismissed_player_id:
            errors.append('dismissal requires dismissed_player_id')
        if not self.dismissal and self.dismissed_player_id:
            errors.append('dismissed_player_id requires dismissal')
        if self.confidence not in ('VERIFIED','PROVISIONAL','UNKNOWN'):
            errors.append('invalid confidence')
        return errors

    def public_record(self):
        # Excludes identifiable junior player fields and raw descriptions.
        return {'innings_id':self.innings_id,'event_sequence':self.event_sequence,
                'ball_label':self.ball_label,'call':self.call.value,
                'contact':self.contact.value,'batter_runs':self.batter_runs,
                'byes':self.byes,'leg_byes':self.leg_byes,
                'wide_extras':self.wide_extras,'no_ball_extras':self.no_ball_extras,
                'other_penalties':self.other_penalties,
                'dismissal':self.dismissal.value if self.dismissal else None,
                'legal_delivery':self.legal_delivery,'total_runs':self.total_runs,
                'bowler_runs_conceded':self.bowler_runs_conceded,
                'bowler_wicket':self.bowler_wicket,'validation_errors':self.validate()}
