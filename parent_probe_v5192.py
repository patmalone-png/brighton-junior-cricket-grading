"""Summarise structural evidence without exposing junior player names or IDs."""
def summarise(items):
    return {'tables':len(items),'ancestor_tag_paths':[x.get('ancestor_tags',[])[:6] for x in items], 'ancestor_attribute_names':[x.get('attribute_names',[])[:20] for x in items], 'nearby_score_pattern_counts':[x.get('score_patterns',0) for x in items], 'innings_identity_verified':False, 'player_identity_verified':False, 'split_period_verified':False}
