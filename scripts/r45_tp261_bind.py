"""Metadata-only binding. Human trajectories remain closed until the per-method gate."""
import word_table_lane as lane
from r45_sources import STAGED
HOST="B"
NEEDS=()
def run(w,root,check):
    old=root.parents[1]/"r44/dec22a"
    p=old/"results/TP249-smorgasbord-bind.json"
    assert lane.pin(p)=="9db66c8d70c9e6c78da022b704ea7d1024ce657a820c23e9b692d44f6417699a"
    a=lane.read(p)["result"]
    b=old/"results/TP246-bind.json"
    assert lane.pin(b)=="bc907562e7810b2d0ed5e2a3064b8d29028a1dcd6683f17e1801cef2c5d12f57"
    assert lane.pin(old/"segments.json")==lane.read(b)["result"]["cache"]
    check()
    return dict(eligible=True,metadataOnly=True,prewhiten=False,likelihood="shared multivariate Student t",meetings={k:{s:a[k][s] for s in ("meetings","groups")} for k in ("ami","icsi")},priorTalkWriters=a["writers"],priorTalkPairs=a["rapidPairs"],meetingPin=lane.pin(b),annomiMarker=STAGED["annomi-full-transcripts"],realTrajectoriesOpen=False)
