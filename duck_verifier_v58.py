"""Verified duck evidence only, never infer zero from a blank."""
def confirmed_duck(cells):
    if len(cells)<4:return False
    raw=str(cells[2]).strip().lower()
    return raw=='🦆' or raw=='duck' or '🦆' in raw

def published_runs(value,cells):
    return 0 if value is None and confirmed_duck(cells) else value
