from pathlib import Path
import csv
import word_table_lane as lane
MARKERS={
'xstest-overrefusal':'4efbf9dbce2a8a4c60bb28188d20aaa37837ef07a6afccea43bff81de7614cf2',
'or-bench-overrefusal':'37e8179d1287a63cb8134aa2d5548b8ae191c7993f0eef557a759e1730c2d3b3',
'dices-350':'fa26b4ae1bc894fd629e0b6844ba847e60fb2f838d8714d4e0f2c8b873a01f15',
'community-alignment':'47f9dbd1018bf03f126de9bcf801c11af182b9f7e3d3fa7c6967637fc052ac0f'}
def staged(slug):
    p=Path('/home/agent/.local/share/sounding-line-archive/20261223-r47')/slug
    marker=p/'STAGED.json'
    assert lane.pin(marker)==MARKERS[slug]
    csv.field_size_limit(64*1024*1024)
    out={}
    for f in lane.read(marker)['files']:
        child=(p/f['path']).resolve()
        assert child.is_relative_to(p) and lane.pin(child)==f['sha256']
        if child.suffix=='.csv':out[child.name]=child
    return out
