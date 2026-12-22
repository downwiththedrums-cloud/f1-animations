# Builds index.html from README.md plus the episode and song blocks below.
# Run: python build.py   (needs: pip install markdown)
import html, os, re
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ZIP = "music/neil-deleo-original-songs.zip"

SONGS = [  # (title, length) - Neil's own songs, from his WAV masters
    ("Inspired by NomadSim", "1:34"), ("Inspired by NomadSim (1)", "1:36"), ("Inspired by NomadSim (2)", "1:36"),
    ("Inspired by NomadSim (3)", "1:53"), ("Inspired by NomadSim (4)", "1:23"), ("Inspired by NomadSim (5)", "0:52"),
    ("Inspired by NomadSim (6)", "1:43"), ("Inspired by NomadSim (7)", "1:09"), ("Inspired by NomadSim (8)", "1:09"),
    ("Inspired by NomadSim (9)", "1:10"), ("8-Bit Dungeon Dash", "0:43"), ("8-Bit Festival Run", "0:56"),
    ("Dungeon Depths", "2:06"),
]

EPISODES = [
    dict(id="long-feng", title="Long Feng: the Burning Man 2026 dragon stage", pill="In progress",
         cls="turn", video="media/longfeng/long_feng_preview.mp4", poster="media/longfeng/thumbnail.png",
         state="Final render (v9) is done. Waiting on Neil's OK to post.",
         facts=["Funktion-One Vero: 7 VX90s a side, Evo 2 fills inside the hangs, V124 subs by the booth and a tall sub tower to the left.",
                "Hang spacing (about 20 m) measured off a DJ-set frame, using the VX90's width as the ruler.",
                "Opens on the 2024 wedding on the dragon. A map intro flies from the whole city down to the stage at 10:00 & K.",
                "Music: Neil's own \"Inspired by NomadSim\" (6) into (7), joined on a bar. Voice: Kokoro bm_george."],
         stills=[("media/longfeng/long_feng_rig_model_vs_photo.jpg", "Model v9 vs a real DJ-set frame"),
                 ("media/longfeng/long_feng_layout_v4_jade.jpg", "City layout from the 2026 measurements"),
                 ("media/longfeng/long_feng_intro_frames_v3.jpg", "Map intro frames"),
                 ("media/longfeng/heat_subs50_all.png", "Our sim: subs at 50 Hz (power alley)"),
                 ("media/longfeng/long_feng_sub_tower_model.jpg", "The triple sub tower"),
                 ("media/longfeng/long_feng_cloud_cars_v3.jpg", "Cloud art cars")]),
    dict(id="moon-stage", title="Texas Eclipse 2024 Moon Stage: the Danley rig", pill="In progress, on hold",
         cls="work", video="media/moon/moon_stage_preview.mp4", poster="media/moon/thumbnail.png",
         state="V2 preview. On hold while Long Feng finishes; the speaker insides and layout are still being checked.",
         facts=["Danley J3-94 tops and BC subs. The insides come from Danley's own X-ray render and a forum cutaway of the BC218.",
                "Story: two point-source tops lose 6 dB per doubling of distance, and a straight row of subs beams a bass lane down the centre.",
                "Sound by Know:Audio and others.",
                "This preview uses a third-party song (Handsome Tiger, \"Resistance Riddim\"). It is not one of Neil's."],
         stills=[("media/moon/stills_sheet.png", "Stills: bass heat map, delay tent, source card"),
                 ("media/moon/heat_map.png", "Our sim: bass across the field")]),
]


def esc(s): return html.escape(s, quote=True)


def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def readme_html():
    md = open(os.path.join(HERE, "README.md"), encoding="utf-8").read()
    # the episodes and songs have their own blocks on the page
    md = re.split(r"\n## 8\. In progress", md)[0]
    body = markdown.markdown(md, extensions=["tables", "fenced_code"])
    heads = []
    def h2(m):
        text = re.sub(r"<[^>]+>", "", m.group(1)); i = "how-" + slug(text); heads.append((i, re.sub(r"^\d+\.\s*", "", text)))
        return f'<h2 id="{i}">{m.group(1)}</h2>'
    body = re.sub(r"<h2>(.*?)</h2>", h2, body)
    return body, heads


def episode(e):
    stills = "".join(f'<figure><a href="{esc(p)}" target="_blank" rel="noopener"><img src="{esc(p)}" alt="{esc(c)}" loading="lazy"></a>'
                     f'<figcaption>{esc(c)}</figcaption></figure>' for p, c in e["stills"])
    facts = "".join(f"<li>{esc(f)}</li>" for f in e["facts"])
    return f'''<article class="card {e["cls"]}" id="{e["id"]}"><div class="body"><div class="ep">
<video controls playsinline preload="metadata" poster="{esc(e["poster"])}" src="{esc(e["video"])}"></video>
<div><div class="meta"><span class="pill {e["cls"]}">{esc(e["pill"])}</span></div>
<h3>{esc(e["title"])}</h3><p class="muted">{esc(e["state"])}</p><ul class="facts">{facts}</ul>
<div class="stills">{stills}</div></div></div></div></article>'''


def main():
    doc, heads = readme_html()
    have_zip = os.path.exists(os.path.join(HERE, ZIP))
    btn = (f'<a class="btn" href="{ZIP}" download>Download all songs (zip)</a>' if have_zip
           else '<span class="btn off">Zip coming soon</span>')
    songs = "".join(f'<li>{esc(t)} <span class="len">{l}</span></li>' for t, l in SONGS)
    nav_how = "".join(f'<a href="#{i}"><span>{esc(t)}</span></a>' for i, t in heads[1:])
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>F1 Animations · How we make them</title>
<link rel="stylesheet" href="static/style.css">
</head>
<body>
<header class="top">
  <div class="bar">
    <a class="logo" href="#top" aria-label="F1 Animations, top of page">
      <svg viewBox="0 0 40 40" aria-hidden="true">
        <rect x="9" y="3" width="22" height="34" rx="2.5" fill="none" stroke="#fff" stroke-width="2.2"/>
        <circle cx="20" cy="11" r="3.6" fill="#c49a45"/>
        <circle cx="20" cy="25" r="7.5" fill="none" stroke="#c49a45" stroke-width="2.4"/>
        <circle cx="20" cy="25" r="2.6" fill="#fff"/>
      </svg>
      <span><b>F1 Animations</b><small>How we make them · Neil De'Leo</small></span>
    </a>
    <span class="updated">Sound-system explainers</span>
  </div>
</header>

<div class="app" id="top">
  <nav class="side" aria-label="Sections">
    <h4>Start</h4>
    <a href="#overview"><span>Overview</span></a>
    <h4>In progress</h4>
    <a href="#long-feng"><span>Long Feng</span><span class="count hot">WIP</span></a>
    <a href="#moon-stage"><span>Moon Stage</span><span class="count">WIP</span></a>
    <h4>How it's made</h4>
    {nav_how}
    <h4>Music</h4>
    <a href="#songs"><span>Neil's songs</span><span class="count">{len(SONGS)}</span></a>
  </nav>

  <main class="main" id="overview">
    <section class="intro">
      <h1>How we make F1 Animations</h1>
      <p class="muted">Short vertical videos that show what is inside a festival sound system. The cabinets turn see-through, a heat map shows where the bass lands, and a narrator talks over Neil's own music. Everything we use is free. Below: the two episodes we're working on, the whole method step by step, and Neil's original songs.</p>
    </section>

    <section class="group" id="in-progress"><header><h2>In progress</h2><span class="pill work">Not finished</span></header>
      {"".join(episode(e) for e in EPISODES)}
    </section>

    <section class="group" id="how"><header><h2>How it's made</h2><span class="pill done">The full method</span></header>
      <div class="doc">{doc}</div>
    </section>

    <section class="group" id="songs"><header><h2>Neil's original songs</h2><span class="pill notes">{len(SONGS)} tracks</span></header>
      <div class="doc">
        <p>Neil's own tracks, and the only music in our videos. They are his: please ask before using one in anything that gets posted.</p>
        <ol class="songs">{songs}</ol>
        {btn}
      </div>
    </section>

    <p class="foot">Made by Neil De'Leo with free tools. Please don't repost the in-progress videos.</p>
  </main>
</div>
</body>
</html>
'''
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
    print("index.html written;", "zip linked" if have_zip else "no zip yet")


if __name__ == "__main__":
    main()
