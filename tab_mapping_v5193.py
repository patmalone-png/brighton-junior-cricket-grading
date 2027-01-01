"""Privacy-safe tab and panel association diagnostics; never auto-accept."""
def analyse(panels):
    return {'panel_count':len(panels),'tab_content_values':[p.get('tab_content') for p in panels], 'panel_ids':[p.get('id') for p in panels], 'aria_controls':[p.get('aria_controls') for p in panels], 'aria_labelledby':[p.get('aria_labelledby') for p in panels], 'table_counts':[p.get('tables',0) for p in panels], 'innings_identity_verified':False,'player_identity_verified':False,'published_wickets_verified':False}
