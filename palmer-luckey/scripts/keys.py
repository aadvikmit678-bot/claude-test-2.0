"""Short keys for the Palmer folder's top-level files: writes <P>/keys.tsv (key, id, name)."""
import sys
P = sys.argv[1]
rules = [("1 sence", "ref_1scene"), ("Startup Reshaping", "geo_doc"), ("anduril drones", "drones"),
         ("anduril edit .mp4", "edit1"), ("anduril edit 2", "edit2"), ("anduril edit montage", "edit_montage"),
         ("anduril fact", "fact"), ("Fight Unfair", "fight_unfair"), ("anduril montage 2", "montage2"),
         ("night vision", "nightvision"), ("BlueChip", "bluechip"), ("WSJ", "wsj"), ("Jake Paul", "jakepaul"),
         ("fighter jet", "jet"), ("Zuckerberg Fired", "zuck_fired"), ("Secret Tech Lab", "secretlab"),
         ("Social Network", "socialnet"), ("Bolt", "bolt"), ("Deleted Scene", "ironman_mk2"),
         ("demo video headset", "headset_demo"), ("autonomous weapons", "min60_auto"), ("deadliest weapon", "rogan"),
         ("War King", "circuit"), ("Billionaires", "billionaires"), ("Palmer luckey.mp3", "vo"),
         ("driving vid", "driving"), ("Pinterest", "pinterest_ref"), ("TED", "ted"), ("Cave", "ironman_cave"),
         ("Putin", "min60_putin"), ("Video by anduril", "anduril_87"), ("Outcompete China", "china")]
out = []
for line in open(f"{P}/tree.tsv", encoding="utf-8"):
    path, kind, fid, name = line.rstrip("\n").split("\t")
    if path or kind != "file":
        continue
    k = next((k for pat, k in rules if pat in name), None)
    assert k, name
    out.append((k, fid, name))
assert len({k for k, _, _ in out}) == len(out)
open(f"{P}/keys.tsv", "w", encoding="utf-8").write("".join("\t".join(r) + "\n" for r in out))
print(len(out), "keys")
