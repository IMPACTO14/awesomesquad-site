#!/usr/bin/env python3
# Refreshes the Telecrisis Revenge facts on awesomesquad.fyi, in place.
#
# The .html pages are the source of the site: Ted and each game's sessions edit them directly, so
# this script never rebuilds a page. It only rewrites the regions marked
#     <!-- gen:NAME -->...<!-- /gen:NAME -->
# from data/revenge.json, which is exported from the Revenge repo with
#     godot --headless -s res://tools/export_site_data.gd -- <site dir>/data/revenge.json
# Everything outside those markers (wording, layout, the Chris and Emergence pages, the devlog)
# is left exactly as it is. To add a fact, put markers around it in the page and a line in REGIONS.
#
# Usage: python3 tools/build_site.py [site dir]          (default: the folder above tools/)
#        python3 tools/build_site.py [site dir] --check  (report what would change, write nothing)
import html, json, os, re, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
CHECK = "--check" in sys.argv
OUT = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
E = html.escape
RV = json.load(open(os.path.join(OUT, "data", "revenge.json"), encoding="utf-8"))

# The hireable classes (the one-of-a-kind legend recruits have no class trial or mastery, so they
# aren't listed as classes)
CLASSES = [c for c in RV["classes"] if c.get("mastery")]
C = RV["counts"]

# ---- Revenge page ----
story = "".join(f'<div class="card"><h3>{E(c["title"])}</h3>' + "".join(f"<p>{E(t)}</p>" for t in c["text"] if t != "First, decide who each of them will be.") + "</div>"
                for c in RV["intro"])
circuits = "".join(f'<tr><td><strong>{E(a["name"])}</strong><br><span class="small muted">Outpost: {E(a["outpost"])}</span></td>'
                   f'<td class="muted">{E(a["desc"])}</td><td>{a["lo"]}–{a["hi"]}</td></tr>' for a in RV["areas"])
def _input_detail(st):
    d = st["help"]
    w, t = st.get("weapons", 0), st.get("techs", [])
    if w:
        d += f' The basic strike of {w} weapon{"s" if w != 1 else ""}.'
    if t:
        d += f' Used by {"techniques such as " if len(t) > 3 else ("the techniques " if len(t) > 1 else "the technique ")}{", ".join(t[:3]) if len(t) != 2 else " and ".join(t)}.'
    return d
inputs = "".join(f'<li data-detail="{E(_input_detail(st))}">{E(st["name"])}<b>{E(st["help"].split(".")[0])}</b></li>' for st in RV["styles"])

# ---- Classes page ----
WEIGHT_COL = {"heavy": "#ff4d5e", "medium": "#f2c14e", "light": "#3fd6ff"}
ccards = []
for c in CLASSES:
    col = WEIGHT_COL.get(c["weight"], "#b46cff")
    weapons = ", ".join(w.capitalize() for w in c["weapons"])
    dodge = f'{round(c["dodge"] * 100)}%' if c["dodge"] else "none"
    ccards.append(f"""
  <article class="card pilot" style="--pc:{col}" id="{c["id"]}">
    <div class="pilot-head"><div><h3>{E(c["name"])}</h3><div class="role">{E(c["role"])} · {E(c["weight"].capitalize())}</div></div><span class="unlock">{E(weapons)}</span></div>
    <p>{E(c["desc"])}</p>
    <ul class="stats"><li>HP <b>{c["hp"]}</b></li><li>Attack <b>{c["atk"]}</b></li><li>Defense <b>{c["def"]}</b></li><li>Speed <b>{c["spd"]}</b></li><li>Move <b>{c["move"]}</b></li><li>Dodge <b>{dodge}</b></li></ul>
    <div class="ability"><strong>{E(c["passive_name"])}:</strong> {E(c["passive_desc"])}</div>
    <div class="ks-title">Signature · {c["signature_cost"]} energy</div>
    <ul class="ks"><li><strong>{E(c["signature"])}</strong> — {E(c["signature_desc"].rstrip("."))}.</li></ul>
    <div class="ks-title" style="margin-top:12px">Mastery</div>
    <ul class="ks"><li><strong>{E(c["mastery"])}</strong> — {E(c["mastery_desc"].rstrip("."))}. <span class="small">Won in {E(c["trial"])}.</span></li></ul>
  </article>""")

# ---- Gallery: the Revenge screenshots (img/shots/<name>.jpg and <name>-sm.jpg, taken with the
# Revenge repo's tools/sim/shot_site.gd.txt) ----
RV_SHOTS = [("rv-refinery", "The refinery circuit: orange pressure tanks, drum clusters and magenta neon"),
            ("rv-scrapyard", "The scrapyard circuit in hot pink and teal: loaded skips, rubble and stacked cargo pods"),
            ("rv-drydock", "The drydock circuit in cyan: long pods, gantry frames and console banks"),
            ("rv-citadel", "The last circuit's arena: violet bulkheads and consoles among monoliths with breathing light strips"),
            ("rv-marked", "Marked fighter: the Federation names who it is going for first, over the board"),
            ("rv-mapfigures", "The map view, with every fighter drawn from its real 3D figure, and the goal over the board"),
            ("rv-machines", "The Federation's machines: the Juggernaut walker, the Arena Hound and the Drone, each animated"),
            ("rv-figures", "The team, rebuilt: faces, jointed limbs, and a different outline for every weapon"),
            ("rv-threeway", "A three-way bout: the Void Wardens start on their own side, between your team (left) and the Federation (right)"),
            ("rv-reticle", "The timing bar on the crosshair: the shot flies at the Trooper while the zone waits under the reticle"),
            ("rv-guide", "The guided first match: a marker by cover, and a card for each step"),
            ("rv-seethrough", "Marg stands in the line of sight, so she fades and the Trooper behind her shows through"),
            ("rv-action", "Over the shoulder: the team steps out for a cup qualifier"),
            ("rv-action-aim", "A target picked: the light pillar, the ring and the attack preview"),
            ("rv-aimed", "Aiming with LT: the crosshair turns red on the head for an aimed shot, +20%"),
            ("rv-trenchworks", "The Trenchworks from the survey camera: three lanes, trench lines and a raised bunker"),
            ("rv-growth", "A growth moment aboard the ship: Weber reaches level 10 and can specialize"),
            ("rv-shooting", "Aiming a real shot: a Trooper crouched behind a crate shows only his head, and the crosshair is on it"),
            ("rv-capes", "Specializations worn into battle: each one's cape and shoulder plate, with pips for milestone feats"),
            ("rv-attack", "A Sweep Bar strike: the bar hangs on the Officer, its zone under the reticle"),
            ("rv-crit", "A Critical lands: the hit marker lights up on the target"),
            ("rv-guard", "Guarding an Officer's strike: the bar hangs on your fighter; guard toward the attacker"),
            ("rv-action-cover", "Behind a barricade: the readout says IN COVER"),
            ("rv-foes", "A Games final: Enforcers, a Corpsman, a Hound and the leader, its weak point on its back"),
            ("rv-sabotage", "Sabotage in the second circuit: two Shield Generators behind their guards, with reinforcements on the way"),
            ("rv-orders", "Orders: spend the team's command points on Press On, All Out, Hold the Line or Rally"),
            ("rv-action-run", "Out of movement, with the enemy line ahead"),
            ("rv-big", "The Tanker Deck, one of the big arenas"),
            ("rv-mortar", "Pack tactics: a mortar marked on fighters standing together"),
            ("rv-action-place", "Placing the team: gold spots mark where each fighter can start"),
            ("rv-placement", "Starting spots on a shaped arena, around an open shaft"),
            ("rv-victory", "Victory: the grade and the match highlights"),
            ("rv-battle", "The optional map view (press V): range outlines and the attack preview"),
            ("rv-map", "The sector map: four circuits"),
            ("rv-quarters", "Team quarters: each fighter on a plinth, wearing their gear"),
            ("rv-skills", "Skills: watch a technique, then try its bar"),
            ("rv-store", "The store, with gear comparisons"),
            ("rv-briefing", "Match briefing: rules, rewards and the line-up"),
            ("rv-training", "Training Grounds: the Lock-On drill"),
            ("rv-title", "Title screen")]
rv_figs = "".join(f'<figure><a href="img/shots/{s}.jpg" data-cap="{E(c)}"><img src="img/shots/{s}-sm.jpg" alt="{E(c)}" loading="lazy"></a><figcaption>{E(c)}</figcaption></figure>'
                  for s, c in RV_SHOTS)

# page -> {region: content}
REGIONS = {
    "index.html": {
        "rv-version": f'v{RV["version"]}',
        "rv-class-count": str(len(CLASSES)),
    },
    "revenge.html": {
        "rv-version": f'v{RV["version"]}',
        "rv-story": story,
        "rv-circuits": circuits,
        "rv-gear-count": str(C["weapons"] + C["armor"] + C["accessories"]),
        "rv-supplies": str(C["supplies"]),
        "rv-rares": str(C["rares"]),
        "rv-input-count": str(len(RV["styles"])),
        "rv-inputs": inputs,
        "rv-class-count": str(len(CLASSES)),
    },
    "classes.html": {
        "rv-classes": "".join(ccards),
    },
    "gallery.html": {
        "rv-version": f'v{RV["version"]}',
        "rv-shots": rv_figs,
    },
}

changed = []
for fname, regions in REGIONS.items():
    path = os.path.join(OUT, fname)
    doc = open(path, encoding="utf-8").read()
    new = doc
    for name, content in regions.items():
        pat = re.compile(r"(<!-- gen:%s -->)(.*?)(<!-- /gen:%s -->)" % (re.escape(name), re.escape(name)), re.S)
        hits = len(pat.findall(new))
        if hits == 0:
            sys.exit(f"{fname}: no <!-- gen:{name} --> region (was it removed by hand?)")
        new = pat.sub(lambda m: m.group(1) + content + m.group(3), new)
    if new != doc:
        changed.append(fname)
        if not CHECK:
            open(path, "w", encoding="utf-8").write(new)

print(("would change" if CHECK else "updated"), changed or "nothing",
      f'(Revenge v{RV["version"]}, {len(CLASSES)} classes, {len(RV_SHOTS)} screenshots)')
