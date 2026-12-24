"""Dungeonmaster zur Klausur: kleiner Webserver ohne Zusatzpakete.

Startcode und TAN der Karte öffnen den nächsten offenen Teil (Start, Station 1 bis 5,
Endkampf). Beide gelten die ganze Klausur. Nach dem Absenden zeigt die Rückmeldung die
Folgen und fordert zum Abmelden auf; wer als Nächstes dran ist, gibt Startcode und TAN
der eigenen Karte ein. Die Lehrerseite zeigt zu jeder Karte die TAN. Auf der Karte ist
immer zu sehen, wo man steht.
Konfiguration über Umgebungsvariablen:
  TAN_GEHEIM (Pflicht), CODE_SEED (Pflicht), PORT (8000), ZUSTAND (/data/zustand.json), CODE_ANZAHL (32),
  LEHRER_PASSWORT_HASH (Pflicht für /lehrer, Benutzername: lehrer),
  LEHRER_CODE (ein oder mehrere Testcodes, durch Komma getrennt, zum Durchspielen).
  PLUGIN_API_TOKEN, PLUGIN_BASE_URL, PLUGIN_NAME (Plugin-API classroom.plugin/1, siehe plugin.py).
"""
import base64
import hashlib
import hmac
import html
import os
import re
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from kampagne import (ALPHABET, BASIS, ZEILEN, auswahl, EIGENSCHAFTEN, HANDLUNGEN, HANDLUNGSHINWEIS, KLASSEN, GEGENSTAENDE, ORTE,
                      STATIONSNAMEN, Kampagne, neue_codes)
from geschichten import STIMMUNG, VOELKER, ZUEGE
from erfolge import SIEGEL, STUFEN, belohnung, sammlung, stufe
import plugin
import rueckblick

FEHL_MAX = 10   # Fehlversuche (falsches Token/Passwort) pro IP bevor gesperrt wird
SPERR_S = 60    # Sperrdauer in Sekunden
_fehlversuche = {}  # ip -> [anzahl, letzte_zeit]


def _gesperrt(ip):
    e = _fehlversuche.get(ip)
    if not e:
        return False
    if time.time() - e[1] > SPERR_S:
        del _fehlversuche[ip]
        return False
    return e[0] >= FEHL_MAX


def _fehlversuch(ip):
    e = _fehlversuche.setdefault(ip, [0, time.time()])
    if time.time() - e[1] > SPERR_S:
        e[0] = 0
    e[0] += 1
    e[1] = time.time()

KARTE = Path(__file__).with_name("static") / "karte.jpg"

SEITE = """<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">{refresh}
<meta name="robots" content="noindex">
<title>Die Prüfung des Magiers Wirth</title><style>
:root{{--tinte:#111;--rot:#9b1c1c;--grau:#eee;--linie:#555}}
*{{box-sizing:border-box}}
body{{font-family:"EB Garamond","Palatino Linotype","Book Antiqua",Palatino,Georgia,serif;margin:0;background:#fff;color:var(--tinte);font-size:1.12rem;line-height:1.5}}
.rahmen{{max-width:68rem;margin:0 auto;padding:1rem}}
header{{border-top:4px double var(--tinte);border-bottom:4px double var(--tinte);padding:.6rem 0;margin-bottom:1.2rem;display:flex;align-items:center;gap:.9rem}}
header h1{{margin:0;font-family:"Cinzel","Palatino Linotype",Palatino,serif;font-variant:small-caps;letter-spacing:.14em;font-size:1.9rem;font-weight:700}}
header .unter{{margin-left:auto;font-size:.95rem;color:var(--linie);font-style:italic}}
.d20{{width:2.6rem;height:2.6rem;flex:none}}
.spalten{{display:grid;grid-template-columns:1fr;gap:1.4rem}}
@media(min-width:56rem){{.spalten{{grid-template-columns:minmax(0,26rem) minmax(0,1fr)}}}}
h2{{font-family:"Cinzel","Palatino Linotype",Palatino,serif;font-size:1.05rem;letter-spacing:.12em;text-transform:uppercase;margin:0 0 .6rem;border-bottom:1px solid var(--tinte);padding-bottom:.25rem}}
.kasten{{border:2px solid var(--tinte);padding:.9rem;margin-bottom:1.2rem;background:#fff;box-shadow:4px 4px 0 var(--grau)}}
label{{display:block;margin-top:.7rem;font-weight:700;font-size:1rem}}
input{{font-size:1.5rem;padding:.35rem .5rem;width:100%;border:2px solid var(--tinte);font-family:"DejaVu Sans Mono",monospace;text-transform:uppercase;background:#fff}}
input:focus{{outline:3px solid var(--rot);outline-offset:1px}}
button{{margin-top:1rem;font-family:"Cinzel","Palatino Linotype",serif;font-size:1.05rem;letter-spacing:.1em;padding:.5rem 1.4rem;border:2px solid var(--tinte);background:var(--tinte);color:#fff;cursor:pointer}}
button:hover{{background:var(--rot);border-color:var(--rot)}}
.ausgabe p{{margin:.3rem 0}}
.ausgabe .ok{{font-weight:700}} .ausgabe .nok{{font-weight:700;color:var(--rot)}}
.ausgabe .kopf{{font-family:"Cinzel","Palatino Linotype",serif;letter-spacing:.08em;font-weight:700;border-bottom:1px solid var(--tinte);padding-bottom:.2rem}}
.code{{margin:.6rem 0;border:4px double var(--rot);padding:.6rem;text-align:center;font-size:2.3rem;font-family:"DejaVu Sans Mono",monospace;letter-spacing:.3em;color:var(--rot)}}
.abmelden{{display:inline-block;padding:.5rem .9rem;margin-top:1rem;border:2px solid;color:var(--tinte);text-decoration:none}}
.abmelden:hover,.abmelden:focus{{background:var(--grau)}}
.anzeige{{max-width:28rem;margin:12vh auto;text-align:center;padding:1rem}}
.anzeige .code{{font-size:clamp(2rem,10vw,4rem);letter-spacing:.18em;padding-left:.78em}}
.anzeige time{{font-variant-numeric:tabular-nums}}
.spalten>div,fieldset,.held dd{{min-width:0;overflow-wrap:anywhere}}
@media(max-width:40rem){{header h1{{font-size:clamp(1rem,5vw,1.6rem);letter-spacing:.06em}}header .unter{{display:none}}.rahmen{{padding:.6rem}}.held{{grid-template-columns:1fr}}}}
.kasten:has(table){{overflow-x:auto}}
.klein{{font-size:.92rem;color:var(--linie)}}
.held{{display:grid;grid-template-columns:auto 1fr;gap:.2rem .8rem;font-size:1rem}}
.held dt{{font-weight:700}} .held dd{{margin:0}}
.karte{{position:relative;border:3px double var(--tinte);padding:4px;background:#fff}}
.karte img,.karte svg{{display:block;width:100%;height:auto}}
.karte svg{{position:absolute;inset:4px;width:calc(100% - 8px);height:calc(100% - 8px)}}
.ortzeile{{font-size:1.05rem;margin:.5rem 0 0}}
.ortzeile b{{font-family:"Cinzel","Palatino Linotype",serif;letter-spacing:.06em}}
a{{color:var(--rot)}}
select{{font-size:1.15rem;padding:.3rem;width:100%;border:2px solid var(--tinte);background:#fff;font-family:inherit}}
input.zahl{{font-size:1.3rem}}
fieldset{{border:1px solid var(--tinte);margin:.8rem 0 0;padding:.4rem .7rem}} legend{{font-weight:700;padding:0 .3rem;font-size:1rem}}
label.opt{{display:flex;gap:.5rem;align-items:flex-start;font-weight:400;margin-top:.25rem;font-size:1.02rem}}
label.opt input{{width:auto;font-size:1rem;margin-top:.3rem}}
button.zweit{{background:#fff;color:var(--tinte)}} button.zweit:hover{{background:var(--grau);color:var(--tinte);border-color:var(--tinte)}}
table{{border-collapse:collapse;width:100%}} td,th{{border:1px solid var(--tinte);padding:.3rem .45rem;text-align:left;font-size:.98rem}}
th{{background:var(--grau)}} code{{font-family:"DejaVu Sans Mono",monospace;font-size:.9em}}
.pulse{{animation:puls 1.6s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes puls{{0%{{transform:scale(.6);opacity:.9}}100%{{transform:scale(1.9);opacity:0}}}}
@media(prefers-reduced-motion:reduce){{.pulse{{animation:none}}}}
</style><link rel="stylesheet" href="/arena.css"></head><body><div class="rahmen"><header>
<svg class="d20" viewBox="0 0 100 100" aria-hidden="true"><polygon points="50,4 92,27 92,73 50,96 8,73 8,27" fill="#111"/><text x="50" y="62" font-size="34" text-anchor="middle" fill="#fff" font-family="Georgia,serif" font-weight="700">20</text></svg>
<h1>Die Prüfung des Magiers Wirth</h1><span class="unter">Q1 Informatik 2026/27</span></header>{inhalt}
<p class="klein">Karte: <i>Gnarsh’s Domain</i>, Cartography by Dyson Logos (dysonlogos.blog), freie Lizenz. Raumnamen und Siegel ergänzt.</p>
</div></body></html>"""

# Mechanische Bedienelemente. Eingabefelder bleiben ohne JavaScript benutzbar.
WERKSTATT = """
<style>
@media(min-width:56rem){.spalten{grid-template-columns:minmax(0,32rem) minmax(0,1fr)}}
.geraet{--metall:#f9f7f0;position:relative;margin:1rem 0;padding:12px;border:3px double #211f1a;
 background:repeating-linear-gradient(123deg,transparent 0 4px,#44352112 4px 5px),var(--metall);
 box-shadow:inset 0 0 0 4px #fff,inset 0 0 0 5px #29261d,0 3px 0 #29261d}
.geraet:before,.geraet:after{content:"";position:absolute;inset:6px;pointer-events:none;
 background:radial-gradient(circle,#fff 1px,#25231e 1.5px 3px,transparent 3.5px) left top/9px 9px no-repeat,
 radial-gradient(circle,#fff 1px,#25231e 1.5px 3px,transparent 3.5px) right top/9px 9px no-repeat}
.geraet:after{transform:rotate(180deg)}
.geraet h3{margin:0 auto .5rem;text-align:center;font-size:1.04rem;font-variant:small-caps;letter-spacing:.08em}
.stifte{display:grid;grid-template-columns:repeat(var(--faecher,3),1fr);margin:0 auto;width:min(100%,17rem);gap:0}
.geraet button{display:inline-grid;place-items:center;min-height:32px;margin:0;padding:0;line-height:1;border:1px solid #24211c;
 background:repeating-linear-gradient(90deg,#f8f6ee 0 3px,#c7c1af 3px 4px);color:#171611;font:bold 1.1rem Georgia,serif;letter-spacing:0}
.geraet button span{background:#fffcf3;padding:0 6px}
.geraet button:is(:hover,:active,:focus-visible) span{color:white;background:#871f1c}
.geraet button:focus-visible{outline:2px solid #871f1c;outline-offset:1px;z-index:2}
.stifte button{margin:0 4px;border-radius:4px 4px 0 0}
.stifte.unten button{border-radius:0 0 4px 4px}
.schloss .etikett{display:block;margin:0 0 .45rem;text-align:center;font-weight:700}
.fenster{display:grid;grid-template-columns:repeat(var(--faecher,3),1fr);width:min(100%,17rem);margin:0 auto;
 box-shadow:0 0 0 2px #24211c;background:linear-gradient(#c5bdab,#fff 32% 65%,#c9c1b2)}
.fenster input{display:block;width:100%;min-width:0;height:3.2rem;margin:0;padding:0;border:0;border-right:1px solid #423e34;
 border-radius:0;background:transparent;text-align:center;box-shadow:none;appearance:none;
 font:bold 1.6rem/1.05 monospace;color:#171611}
.fenster input:last-child{border-right:0}
.fenster input:focus{outline:none}
.fenster:has(input:focus){outline:3px solid #871f1c;outline-offset:2px}
.fackeln{display:grid;grid-template-columns:repeat(auto-fit,minmax(5rem,1fr));gap:12px;margin:.8rem 0 .3rem}
.fackel{position:relative;display:grid;justify-items:center;gap:.2rem;padding:.7rem .3rem .6rem;cursor:pointer;font-weight:400;
 border:3px double #211f1a;background:repeating-linear-gradient(123deg,transparent 0 4px,#44352112 4px 5px),linear-gradient(#ece7d8,#d6cfbc);
 box-shadow:inset 0 0 0 3px #f6f2e6,0 3px 0 #29261d;transition:background .25s,box-shadow .25s}
.fackel input{position:absolute;opacity:0;width:1px;height:1px;margin:0}
.fackel svg{width:3.3rem;height:auto;overflow:visible}
.fackel .aussen,.fackel .innen,.fackel .kern{transform-box:fill-box;transform-origin:50% 100%;transform:scale(.3);fill:#3d3830;opacity:.7;transition:transform .3s,fill .3s,opacity .3s}
.fackel .schale{fill:#211f1a}.fackel .stab{fill:#5b4630;stroke:#211f1a;stroke-width:2}
.fackel:has(input:checked){background:linear-gradient(#fdf0c9,#f0c97c);border-color:#871f1c;
 box-shadow:inset 0 0 0 3px #fff6dd,0 0 18px 3px #e69a2877,0 3px 0 #29261d}
.fackel:has(input:checked) svg{filter:drop-shadow(0 0 7px #f6a623)}
.fackel:has(input:checked) .aussen{fill:#c8350f;transform:scale(1);opacity:1;animation:flackern 1s ease-in-out infinite alternate}
.fackel:has(input:checked) .innen{fill:#f6a623;transform:scale(1);opacity:1;animation:flackern .8s ease-in-out infinite alternate-reverse}
.fackel:has(input:checked) .kern{fill:#fff3b0;transform:scale(1);opacity:1}
.fackel:has(input:focus-visible){outline:3px solid #871f1c;outline-offset:2px}
@keyframes flackern{from{transform:scale(1) rotate(-2.5deg)}to{transform:scale(1.07,.94) rotate(2.5deg)}}
.brennt{min-height:1.4em;text-align:center;margin:.4rem 0 0;font-style:italic}
@media(max-width:480px){.fenster input{font-size:1.35rem}.geraet{padding:10px}}
@media(prefers-reduced-motion:reduce){.fackel,.fackel:before{transition:none;animation:none!important}}
</style>
<script>
document.addEventListener('DOMContentLoaded',()=>{
 const zeichen='__ZEICHEN__';
 document.querySelectorAll('.schloss').forEach(box=>{
  const zellen=[...box.querySelectorAll('.fenster input')];
  const sauber=text=>text.toUpperCase().replace(/[^A-Z0-9]/g,'');
  box.querySelectorAll('button').forEach(knopf=>knopf.onclick=()=>{
   const i=Number(knopf.dataset.stelle),delta=Number(knopf.dataset.schritt);
   const alt=zeichen.indexOf(zellen[i].value.toUpperCase());
   zellen[i].value=zeichen[alt<0?(delta>0?0:zeichen.length-1):(alt+delta+zeichen.length)%zeichen.length];
   zellen[i].focus();
  });
  zellen.forEach((zelle,i)=>{
   zelle.addEventListener('focus',()=>zelle.select());
   zelle.addEventListener('input',()=>{
    zelle.value=sauber(zelle.value).slice(-1);
    if(zelle.value&&i<zellen.length-1)zellen[i+1].focus();
   });
   zelle.addEventListener('keydown',e=>{
    if(e.key.length===1&&!e.ctrlKey&&!e.metaKey&&!e.altKey)zelle.value='';
    else if(e.key==='Backspace'&&!zelle.value&&i>0){zellen[i-1].value='';zellen[i-1].focus();e.preventDefault();}
    else if(e.key==='ArrowLeft'&&i>0){zellen[i-1].focus();e.preventDefault();}
    else if(e.key==='ArrowRight'&&i<zellen.length-1){zellen[i+1].focus();e.preventDefault();}
   });
   zelle.addEventListener('paste',e=>{
    const text=sauber((e.clipboardData||window.clipboardData).getData('text'));
    if(text.length<2)return;
    e.preventDefault();
    [...text].slice(0,zellen.length).forEach((c,k)=>{zellen[k].value=c;});
    (zellen[Math.min(text.length,zellen.length)-1]||zelle).focus();
   });
  });
 });
 const reihen=[...document.querySelectorAll('.werte .wert')];
 if(reihen.length){
  const sperren=()=>{
   const belegt=reihen.map(r=>{const a=r.querySelector('input:checked');return a?a.value:"";}).filter(v=>v);
   reihen.forEach(r=>{const eigen=r.querySelector('input:checked');
    for(const i of r.querySelectorAll('input'))i.disabled=!!i.value&&i!==eigen&&belegt.includes(i.value);});
  };
  reihen.forEach(r=>r.addEventListener('change',sperren));sperren();
 }
 const raetsel=[...document.querySelectorAll('input[type=radio][name=q]')];
 let gewaehlt=raetsel.find(r=>r.checked)||null;
 raetsel.forEach(r=>r.addEventListener('click',()=>{ // erneuter Klick nimmt die Antwort zurück
  if(gewaehlt===r){r.checked=false;gewaehlt=null;}else{gewaehlt=r;}
 }));
 document.querySelectorAll('.fackeln').forEach(reihe=>{
  const anzeige=reihe.parentNode.querySelector('.brennt');
  const felder=[...reihe.querySelectorAll('input')];
  let stand=felder.filter(f=>f.checked).length;
  const setzen=n=>{
   stand=n;felder.forEach((f,i)=>{f.checked=i<n;});
   anzeige.textContent=n?(n==1?'Es brennt 1 Fackel.':'Es brennen '+n+' Fackeln.'):'Noch brennt keine Fackel.';
  };
  // Die n-te Fackel anzuklicken entzündet die ersten n und löscht den Rest.
  // Ein Klick auf die letzte brennende Fackel löscht sie.
  felder.forEach((f,i)=>f.addEventListener('change',()=>setzen(i+1==stand?i:i+1)));
  setzen(stand);
 });
});
</script>"""


def schloss(name, titel, laenge=3, autofokus=False):
    """Ein Schloss aus einzelnen Fächern: drehen oder tippen, ohne JavaScript benutzbar.

    Jedes Zeichen hat sein eigenes Feld. So hängt die Lage der Zeichen nicht an
    der Breite der Schrift, die der Browser gerade für monospace einsetzt.
    """
    def walzen(delta):
        return "".join('<button type="button" tabindex="-1" data-stelle="%d" data-schritt="%d" aria-label="%s Stelle %d %s"><span>%s</span></button>'
                       % (i, delta, html.escape(titel), i+1, "vor" if delta > 0 else "zurück", "▲" if delta > 0 else "▼")
                       for i in range(laenge))
    fenster = "".join('<input class="zelle" name="%s%d" maxlength="1" autocomplete="off" spellcheck="false" '
                      'aria-label="%s Stelle %d"%s>'
                      % (name, i, html.escape(titel), i, " autofocus" if autofokus and i == 1 else "")
                      for i in range(1, laenge + 1))
    return ('<div class="geraet schloss" style="--faecher:%d"><span class="etikett">%s</span>'
            '<div class="stifte">%s</div><div class="fenster">%s</div>'
            '<div class="stifte unten">%s</div></div>'
            % (laenge, html.escape(titel), walzen(1), fenster, walzen(-1)))


TAFELN = {
    1: ("Die Fackeln des Wächters", "Zähle in %s nur die Kreuze unter „Richtig“. Entzünde genauso viele Fackeln. Die Fackeln werden nur einmal geprüft."),
    2: ("Die Fackeln der Schreibstube", "Zähle in %s nur die Kreuze unter „Richtig“. Entzünde genauso viele Fackeln. Die Fackeln werden nur einmal geprüft."),
    3: ("Die Fackeln des Archivs", "Zähle in %s nur die Kreuze unter „Richtig“. Entzünde genauso viele Fackeln. Die Fackeln werden nur einmal geprüft."),
    4: ("Die Fackeln der Fallenkammer", "Zähle in %s nur die Kreuze unter „Richtig“. Entzünde genauso viele Fackeln. Die Fackeln werden nur einmal geprüft."),
    5: ("Die Fackeln des Horts", "Zähle in %s nur die Kreuze unter „Richtig“. Dieser Block ist im Heft nicht markiert. Entzünde genauso viele Fackeln. Die Fackeln werden nur einmal geprüft."),
}


def tafel(n, gruppe, v):
    quelle, anzahl, _ = auswahl(gruppe, n)
    titel, text = TAFELN[n]
    gewaehlt = set(v.get("a", []))
    svg = ('<svg viewBox="0 0 64 100" aria-hidden="true"><path class="aussen" d="M32 2C46 22 58 34 54 54C52 66 43 72 32 72C21 72 12 66 10 54C6 38 20 28 32 2Z"/>'
           '<path class="innen" d="M32 28C41 42 44 52 39 60C37 64 27 64 25 60C20 52 24 42 32 28Z"/>'
           '<path class="kern" d="M32 46C37 52 37 58 32 62C27 58 27 52 32 46Z"/>'
           '<path class="schale" d="M12 66H52L45 82H19Z"/><rect class="stab" x="27" y="80" width="10" height="18" rx="3"/></svg>')
    fackeln = "".join(
        '<label class="fackel"><input type="checkbox" name="a" value="%d"%s aria-label="Fackel %d">%s</label>' % (
            k, " checked" if str(k) in gewaehlt else "", k, svg)
        for k in range(1, anzahl + 1))
    return ('<div class="geraet"><h3>%s</h3><p class="klein" style="text-align:center">%s</p>'
            '<div class="fackeln">%s</div><p class="brennt" aria-live="polite"></p></div>' % (
                html.escape(titel), html.escape(text % quelle), fackeln))


SEITE = SEITE.replace("</head>", WERKSTATT.replace("__ZEICHEN__", ALPHABET).replace("{", "{{").replace("}", "}}") + "</head>")

STIL = """
<style>
.rahmen{background:#fff}
header h1{font-size:clamp(1.15rem,3.2vw,1.9rem)}
.kasten{border:3px double #211f1a;box-shadow:none;background:linear-gradient(#fffefa,#fbf8ee)}
.spuren{margin:.2rem 0 1rem;padding:.1rem .8rem;border-left:3px solid #8a7a52;background:#f6f1e2;font-style:italic;font-size:1rem}
.spuren .spur{margin:.55rem 0}.spuren .spur b{font-style:normal;font-variant:small-caps;letter-spacing:.06em;color:#5b4b24;margin-right:.3rem}
.spuren .geist{color:#2f3b4a;border-left:3px solid #7d8ea3;padding-left:.5rem;margin-left:-.55rem}
h2{display:flex;align-items:center;gap:.5rem}
h2:before{content:"";flex:none;width:.6rem;height:.6rem;background:#871f1c;transform:rotate(45deg)}
button,.abmelden{font-family:"Cinzel","Palatino Linotype",Palatino,serif;font-variant:small-caps;letter-spacing:.1em;font-weight:700;
 background:#211f1a;color:#fff;border:2px solid #211f1a;box-shadow:inset 0 0 0 2px #fbf8ee,inset 0 0 0 3px #211f1a;padding:.55rem 1.5rem;cursor:pointer;text-decoration:none;display:inline-block}
button:hover,button:focus-visible{background:#871f1c;border-color:#871f1c}
.abmelden,button.zweit{background:#fbf8ee;color:#211f1a}
.abmelden:hover,.abmelden:focus-visible,button.zweit:hover{background:#eee;color:#211f1a;border-color:#211f1a}
.geraet button{font-variant:normal;box-shadow:none;padding:0}
select{appearance:none;-webkit-appearance:none;border:2px solid #211f1a;border-radius:0;font:inherit;font-size:1.1rem;padding:.4rem 2.2rem .4rem .6rem;
 background:linear-gradient(#fffdf5,#f1ebd8);box-shadow:inset 0 0 0 2px #fbf8ee,inset 0 0 0 3px #211f1a;
 background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='14' height='9'%3E%3Cpath d='M1 1l6 6 6-6' fill='none' stroke='%23211f1a' stroke-width='2'/%3E%3C/svg%3E"),linear-gradient(#fffdf5,#f1ebd8);
 background-repeat:no-repeat,no-repeat;background-position:right .7rem center,0 0}
fieldset{border:0;padding:0;margin:1rem 0 0}
legend{padding:.1rem .7rem;margin-bottom:.4rem;background:#211f1a;color:#fff;font-variant:small-caps;letter-spacing:.08em;font-size:.98rem}
label.opt{position:relative;display:flex;gap:.7rem;align-items:center;margin:.4rem 0;padding:.45rem .7rem;cursor:pointer;
 border:2px solid #211f1a;background:linear-gradient(#fffdf5,#f4efdf);font-weight:400}
label.opt input{position:absolute;opacity:0;width:1px;height:1px;margin:0}
label.opt:before{content:"";flex:none;width:1.15rem;height:1.15rem;border-radius:50%;border:2px solid #211f1a;background:#fff;box-shadow:inset 0 0 0 3px #fff}
label.opt:has(input:checked){border-color:#871f1c;background:#f6ead6}
label.opt:has(input:checked):before{background:#871f1c;border-color:#871f1c}
label.opt:has(input:focus-visible){outline:3px solid #871f1c;outline-offset:1px}
label.opt b{font-family:"Cinzel","Palatino Linotype",serif;margin-right:.2rem}
.werte{display:grid;gap:.4rem;margin:.6rem 0 0}
.wert{display:grid;grid-template-columns:1fr auto;align-items:center;gap:.6rem;padding:.3rem .5rem;
 border:2px solid #211f1a;background:linear-gradient(#fffdf5,#f4efdf)}
.wert .name{font-weight:700;font-variant:small-caps;letter-spacing:.05em}
.chips{display:grid;grid-template-columns:repeat(4,2.7rem);gap:.25rem}
.chip{position:relative;margin:0;padding:0;border:0;background:none;cursor:pointer;font-weight:400}
.chip input{position:absolute;opacity:0;width:1px;height:1px;margin:0}
.chip span{display:grid;place-items:center;height:2.15rem;border:2px solid #211f1a;background:#fbf8ee;
 font:700 1rem "Cinzel","Palatino Linotype",serif;font-variant-numeric:tabular-nums}
.chip:has(input:checked) span{background:#211f1a;color:#fff6e2;box-shadow:inset 0 0 0 2px #fbf8ee}
.chip:has(input:focus-visible) span{outline:3px solid #871f1c;outline-offset:1px}
.chip:has(input:disabled) span{color:#b3ab97;border-color:#b3ab97;background:#f1ece0;text-decoration:line-through}
.klassen,.voelker{display:grid;grid-template-columns:repeat(auto-fit,minmax(6.4rem,1fr));gap:.5rem;margin:.35rem 0 0}
.wahlkarte{position:relative;display:grid;justify-items:center;gap:.3rem;margin:0;padding:.6rem .25rem .45rem;cursor:pointer;
 border:2px solid #211f1a;background:linear-gradient(#fffdf5,#f1ebd8);font-weight:400;text-align:center;font-size:.95rem}
.wahlkarte input{position:absolute;opacity:0;width:1px;height:1px;margin:0}
.wahlkarte svg{width:2.5rem;height:2.5rem;color:#211f1a}
.wahlkarte b{font-family:"Cinzel","Palatino Linotype",serif;font-variant:small-caps;letter-spacing:.03em;font-size:.88rem;
 hyphens:auto;overflow-wrap:break-word;line-height:1.15}
.wahlkarte:has(input:checked){border-color:#871f1c;background:linear-gradient(#fdf0c9,#f0c97c);box-shadow:inset 0 0 0 2px #fff6dd}
.wahlkarte:has(input:checked) svg{color:#871f1c}
.wahlkarte:has(input:focus-visible){outline:3px solid #871f1c;outline-offset:2px}
@media(max-width:30rem){.chips{grid-template-columns:repeat(4,1fr)}.wert{grid-template-columns:1fr}}
.ausgabe p{margin:.35rem 0}
.ausgabe p.stimmung,.ausgabe p.stimmung.ok,.ausgabe p.stimmung.nok{font-weight:400}
.stimmung{font-style:italic;color:#332e26}
.nok{font-weight:700;color:#871f1c}
.uebergabe{border-left:8px double #211f1a}
.uebergabe p.ok{color:#1f5a2f;font-weight:700;margin:.2rem 0 .6rem}
.schritte{margin:.4rem 0 1rem;padding-left:1.4rem}.schritte li{margin:.45rem 0;padding-left:.2rem}
.geschichte{margin:.3rem 0 .9rem;padding:.1rem .9rem;border-left:3px solid #8a7a52;background:#f6f1e2}
.geschichte p{margin:.55rem 0}
.ergebnis{list-style:none;margin:.2rem 0 .9rem;padding:0;display:grid;gap:.45rem}
.ergebnis li{display:grid;grid-template-columns:2.3rem 1fr;gap:.2rem .8rem;align-items:center;padding:.55rem .7rem;border:1px solid #d8d0bb;border-left-width:6px;background:#fff}
.ergebnis .abz{display:grid;place-items:center;width:2.1rem;height:2.1rem;border-radius:50%;color:#fff;font:700 1.15rem/1 Georgia,serif;font-style:normal}
.ergebnis .marke{display:block;font-family:"Cinzel","Palatino Linotype",Palatino,serif;font-size:.74rem;font-variant:small-caps;letter-spacing:.1em;text-transform:uppercase;color:#5b5446}
.ergebnis li div span{display:block;font-weight:700;font-size:1.08rem}
.ergebnis small{display:block;font-size:.9rem;color:#5b5446;margin-top:.1rem}
.ergebnis li.ok{border-left-color:#1f5a2f;background:#f0f7ee}.ergebnis li.ok .abz{background:#1f5a2f}.ergebnis li.ok .abz:before{content:"✓"}
.ergebnis li.nok{border-left-color:#871f1c;background:#fbeeea}.ergebnis li.nok .abz{background:#871f1c}.ergebnis li.nok .abz:before{content:"✕"}
.ergebnis li.nok span,.ergebnis li.nok .marke{color:#871f1c}
.ergebnis li.gut{border-left-color:#8a6d1a;background:#fbf4de}.ergebnis li.gut .abz{background:#8a6d1a}.ergebnis li.gut .abz:before{content:"+"}
.ergebnis li.info{border-left-color:#3b4a63;background:#eef1f6}.ergebnis li.info .abz{background:#3b4a63}.ergebnis li.info .abz:before{content:"i"}
.ergebnis li.ok .marke{color:#1f5a2f}.ergebnis li.gut .marke{color:#6b5412}.ergebnis li.info .marke{color:#3b4a63}
.ausgabe p.weiter{margin:.8rem 0 0;padding:.5rem .8rem;border:2px solid #211f1a;background:#fff}
.ausgabe p.weiter small{display:block;font-size:.92rem;color:#5b5446;margin-top:.15rem}
.spaltenhinweis{display:flex;gap:1rem;align-items:center;margin:.4rem 0}
.spaltenhinweis p{margin:0}
.spaltenmarke{flex:none;display:grid;justify-items:center;min-width:5.4rem;padding:.35rem .6rem;border:3px double #211f1a;background:#fff}
.spaltenmarke small{font-family:"Cinzel","Palatino Linotype",serif;font-size:.7rem;letter-spacing:.1em;text-transform:uppercase}
.spaltenmarke b{font-family:"Cinzel","Palatino Linotype",serif;font-size:1.9rem;line-height:1.1;color:#871f1c}
.spaltenband{display:grid;grid-template-columns:repeat(7,1fr);margin:.6rem 0 .2rem;border:1px solid #211f1a;font-size:.85rem;text-align:center}
.spaltenband span{padding:.3rem .1rem;border-right:1px solid #211f1a;color:#8a836f;background:#f1eee4}
.spaltenband span:last-child{border-right:0}
.spaltenband .jetzt{background:#871f1c;color:#fff;font-weight:700}
.hinweis{margin:.2rem 0 .9rem;padding:.6rem .8rem;border:2px solid #871f1c;border-left-width:8px;background:#fbeeea;color:#6b1612}
.hinweis b{display:block;font-family:"Cinzel","Palatino Linotype",serif;letter-spacing:.06em;font-variant:small-caps}
.fehlt{outline:2px solid #871f1c;outline-offset:2px}
label.opt.gesperrt{opacity:.6;cursor:not-allowed;background:#ece8dc;border-color:#b8b1a0;color:#6e6757}
label.opt.gesperrt:before{border-color:#a39c89;background:#ddd8c8;box-shadow:none}
label.opt.gesperrt small{display:block;margin-top:.15rem;font-size:.88rem;color:#871f1c}
label.opt.handlung span{display:block}
label.opt.handlung .stil{display:inline-block;margin-left:.5rem;padding:0 .45rem;border:1px solid #211f1a;font-size:.72rem;font-style:normal;font-variant:small-caps;letter-spacing:.08em;vertical-align:middle;background:#fff}
label.opt.handlung small{display:block;margin-top:.15rem;font-size:.9rem;color:#5b5446}
.verteilungen{display:grid;grid-template-columns:repeat(auto-fill,minmax(15rem,1fr));gap:1rem 1.4rem;margin-top:.6rem}
.verteilung h3{margin:0 0 .3rem;font-size:.95rem;font-family:"Cinzel","Palatino Linotype",serif;letter-spacing:.05em;border-bottom:1px solid #211f1a}
.verteilung table{width:100%}.verteilung td{border:0;padding:.1rem .3rem;font-size:.92rem}.verteilung td.zahl{text-align:right;width:2rem;font-weight:700}
.verteilung td:last-child{width:45%}.bal{display:block;height:.7rem;background:#871f1c;min-width:1px}
.verteilung .klein{margin:.2rem 0 0}
.tipp{border-bottom:1px dotted #5b5446;cursor:help}
.erfolgsliste{margin:.3rem 0 0;padding-left:1.1rem;max-width:30rem;font-size:.9rem}.erfolgsliste li{margin:.15rem 0}
td details summary{cursor:pointer;font-weight:700}
.uebergabe .klein{margin:.7rem 0 0;font-size:.9rem;color:#5b5446}
</style>
"""
STIL += """<style>
.chronik{background:linear-gradient(125deg,#10232c,#213d42);color:#fff7e2;padding:clamp(1rem,3vw,2rem);margin-bottom:1rem;border-radius:.6rem}
.chronik h2{color:#ffdc93;font:normal clamp(1.7rem,4vw,2.7rem) Georgia,serif;text-transform:none;letter-spacing:0;border:0;margin:.3rem 0 1rem}
.chronik img{float:right;max-width:22%}
.chronik a{display:inline-block;background:#ffdc93;color:#182128;text-decoration:none;padding:.55rem 1rem;font:bold 1rem system-ui;border-radius:.3rem}
.chronik a:hover{background:white}
.chronik p{margin:.65rem 0}
.chronik .werte{clear:both;display:grid;grid-template-columns:repeat(auto-fit,minmax(7rem,1fr));gap:.75rem;border-block:1px solid #ffdc9366;padding:1rem 0;margin:1.2rem 0;font:1rem system-ui}
.chronik strong{display:block;color:#ffdc93;font:2.4rem Georgia,serif}
.chronik .preis{color:#ffdc93}
#statistik{margin-bottom:1rem}
#statistik summary{cursor:pointer;font-weight:bold;padding:.7rem;background:#f4efe4}
</style>"""
SEITE = SEITE.replace("</head>", STIL.replace("{", "{{").replace("}", "}}") + "</head>")

# Der Magier gehört hinter die Anmeldung: sein Bild steht nur im internen Bereich (/lehrer).
WIRTH = '<img class="wirth" src="/wirth.svg" alt="Magier Wirth mit blauer Brille und Sternenstab" width="150" height="165">'
WIRTH_LEHRER = ('<div class="kasten begruessung">' + WIRTH +
                '<p>„Unter dem Schloss von Usingen wacht Siebelzahn.“<br><b>Magier Wirth</b> '
                '– sein Bild erscheint nur hier im internen Bereich.</p></div>')

FORMULAR = ('<div class="kasten"><h2>Der Kellereingang</h2>'
            '<p>Unter dem Schloss von Usingen wacht der Drache Siebelzahn. Magier Wirth prüft dich auf dem Weg zu ihm an fünf Stationen. '
            'Stelle den Startcode deiner Karte ein. Danach fragt der Keller nach der TAN für deinen nächsten Teil.</p>'
            '<form method="post" action="/" autocomplete="off">'
            + schloss("code", "Dein Startcode", autofokus=True) +
            '<button type="submit">Eintreten</button></form></div>')

# So heißen die Spalten der TAN-Tabelle auf der Karte (Reihenfolge wie kampagne.ZEILEN).
SPALTEN = ("Start", "1", "2", "3", "4", "5", "Kampf")


def tan_formular(kampagne, wurzel, fehler=""):
    """Zweiter Schritt der Anmeldung: Der Startcode nennt die Karte, jetzt wird die TAN zum nächsten Teil verlangt."""
    code = kampagne.stand_code(wurzel)
    zeile = kampagne.zeile_von(code)
    teil = ZEILEN[zeile]
    meldung = '<p class="nok">%s</p>' % html.escape(fehler) if fehler else ""
    band = "".join('<span class="%s">%s</span>' % ("jetzt" if i == zeile else "", html.escape(n)) for i, n in enumerate(SPALTEN))
    return ('<div class="kasten"><h2>Deine TAN</h2>'
            '<p>Startcode <b class="kennung">%s</b> · Gruppe %s. Als Nächstes ist <b>%s</b> dran.</p>%s'
            '<div class="spaltenhinweis"><div class="spaltenmarke"><small>TAN-Spalte</small><b>%s</b></div>'
            '<p>Suche in der TAN-Tabelle deiner Karte die <b>Spalte „%s“</b> und gib die TAN darunter ein. '
            'Gemeint ist die Überschrift der Spalte, nicht die Nummer einer Station im Heft.</p></div>'
            '<div class="spaltenband" aria-hidden="true">%s</div>'
            '<form method="post" action="/" autocomplete="off">'
            '<input type="hidden" name="schritt" value="tan"><input type="hidden" name="code" value="%s">%s'
            '<button type="submit">Öffnen</button> <a class="abmelden" href="/abmelden">Anderer Startcode</a></form></div>'
            % (html.escape(wurzel), kampagne.gruppe(wurzel), teil, meldung, html.escape(SPALTEN[zeile]),
               html.escape(SPALTEN[zeile]), band, html.escape(wurzel),
               schloss("tan", "TAN aus Spalte „%s“" % SPALTEN[zeile], autofokus=True)))


ENTSCHEIDUNGEN = {
    1: ("Entscheidung 1", "w", "e1",
        ("Höflich um Durchlass bitten", "Das Tor aufstemmen (Stärke +1 nötig)", "Dem Golem ein Rätsel stellen (Intelligenzprobe um Siegel und Schutzrune)")),
    3: ("Entscheidung 2", "g", "e3",
        ("Ich bringe den Ring zu Eddas Tochter", "Ich stecke ihn mir selbst an den Finger", "Ich lasse den Ring im Buch und bitte Edda um Beistand")),
    5: ("Entscheidung 3", "b", "e5",
        ("Beim Sortieren helfen (dein erster Angriff im Endkampf trifft sicher)", "Verhandeln (Charisma +1 nötig, 1 Schaden weniger je Treffer)", "Den Drachen zum Armdrücken herausfordern (Probe auf Stärke)")),
}
ABMELDEN = '<a class="abmelden" href="/abmelden">Abmelden</a>'
# Übergabe: Nach jedem Teil wird der Bildschirm frei; die nächste Person nimmt Startcode und TAN ihrer Karte.
UEBERGABE = ('<div class="kasten uebergabe"><h2>Teil abgeschlossen</h2>'
             '<p class="ok">Dein Ergebnis ist gespeichert.</p>'
             '<ol class="schritte">'
             '<li><b>Jetzt abmelden.</b> Der Bildschirm wird für die nächste Person frei.</li>'
             '<li><b>Wer als Nächstes dran ist</b>, gibt Startcode und TAN der eigenen Karte ein. '
             'Das kann auch jemand anderes aus der Gruppe sein.</li></ol>'
             '<a class="abmelden" href="/abmelden">Abmelden</a>'
             '<p class="klein">Ohne Klick meldet sich dieser Bildschirm nach drei Minuten selbst ab.</p></div>')
ABGEMELDET = ('<div class="kasten ausgabe"><h2>Abgemeldet</h2>'
              '<p>Dein Stand ist gespeichert, der Bildschirm ist frei. '
              'Die nächste Person gibt unten Startcode und TAN ihrer Karte ein.</p></div>')


def _vorzeichen(zahl):
    return ("+%d" % zahl) if zahl > 0 else "−%d" % -zahl


def voraussetzung(n, j, eig):
    """Warum die Wahl j (0 bis 2) an Station n gesperrt ist, sonst leer. `eig` ist (Stärke, Geschick, Intelligenz, Charisma)."""
    if not eig:
        return ""
    if (n, j) == (1, 1) and eig[0] < 1:
        return "Nicht wählbar: Dafür brauchst du Stärke +1 oder mehr. Deine Stärke ist %s." % _vorzeichen(eig[0])
    if (n, j) == (5, 1) and eig[3] < 1:
        return "Nicht wählbar: Dafür brauchst du Charisma +1 oder mehr. Dein Charisma ist %s." % _vorzeichen(eig[3])
    return ""


def _radio(name, wert, text, vorbelegt, gesperrt=""):
    if gesperrt:
        return ('<label class="opt gesperrt"><input type="radio" name="%s" value="%s" disabled> <span><b>%s</b> %s'
                '<small>%s</small></span></label>' % (name, wert, html.escape(str(wert)), html.escape(text), html.escape(gesperrt)))
    return '<label class="opt"><input type="radio" name="%s" value="%s"%s> <span><b>%s</b> %s</span></label>' % (
        name, wert, " checked" if vorbelegt.get(name) == wert else "", html.escape(str(wert)) if len(str(wert)) == 1 else "", html.escape(text))


SPURTITEL = {"legende": "Legende", "spur": "Überbleibsel", "begegnung": "Begegnung", "geist": "Ein Geist"}


def absatz(z, klasse=""):
    """Stimmungstext kursiv, Anweisungen und Rückmeldungen aufrecht."""
    if z.startswith(STIMMUNG):
        return '<p class="%s">%s</p>' % (" ".join(filter(None, ("stimmung", klasse))), html.escape(z[1:]))
    attr = ' class="%s"' % klasse if klasse else ""
    return "<p%s>%s</p>" % (attr, html.escape(z))


def spurenblock(m):
    """Was frühere Helden hier hinterlassen haben. Rein erzählerisch, ohne Wirkung auf die Werte."""
    spur = m["story"].get("spur") or []
    if not spur:
        return ""
    absaetze = "".join('<p class="spur %s"><b>%s</b> %s</p>' % (art, SPURTITEL.get(art, ""), html.escape(text)) for art, text in spur)
    return '<aside class="spuren" aria-label="Spuren im Dungeon">%s</aside>' % absaetze


def handlung_radio(runde, j, zug, eig, v):
    """Eine der drei Handlungen eines Angriffs: Name, Tat und, was sie bewirkt."""
    name, tat, _, _ = zug["optionen"][j]
    hinweis = HANDLUNGSHINWEIS[j]
    if j == 2:
        index = zug["liste"]
        hinweis = hinweis % EIGENSCHAFTEN[index]
        if eig:
            hinweis += " Dein Wert: %s." % _vorzeichen(eig[index]).replace("+0", "0")
    wert = "ABC"[j]
    ist = " checked" if v.get("e%d" % runde) == wert else ""
    return ('<label class="opt handlung"><input type="radio" name="e%d" value="%s"%s> <span><b>%s</b> %s'
            '<em class="stil">%s</em><small>%s</small></span></label>' % (
                runde, wert, ist, wert, html.escape(name), HANDLUNGEN[j], html.escape(tat + " " + hinweis)))


def maskenformular(m, tan, code, v=None, hinweis="", fehlt=()):
    """Eingabemaske zum offenen Teil: Heldenbogen am Anfang, danach die Felder der Station."""
    v = v or {}
    teile = []
    gruppe = m["gruppe"]
    if m["art"] == "start":
        titel = "Dein Held"
        teile.append("<p>Bevor du hinabsteigst, entscheidest du, wer in den Keller geht. Dein Held bleibt die ganze Prüfung derselbe. "
                     "Erfolge, die du unterwegs sammelst, zählen nicht für die Note.</p>")
        teile.append("<p>Verteile +2, +1, −1 und −2 auf die vier Eigenschaften. Jeder Wert kommt genau einmal vor.</p>")
        werte = "".join(
            '<div class="wert%s"><span class="name">%s</span><div class="chips">%s</div></div>' % (
                " fehlt" if k in fehlt else "", name, "".join(
                    '<label class="chip"><input type="radio" name="%s" value="%s"%s><span>%s</span></label>'
                    % (k, w, " checked" if v.get(k) == w else "", t)
                    for w, t in (("2", "+2"), ("1", "+1"), ("-1", "−1"), ("-2", "−2"))))
            for k, name in zip("sgic", EIGENSCHAFTEN))
        teile.append('<div class="werte">%s</div>' % werte)
        teile.append("<fieldset%s><legend>Deine Klasse</legend><div class=\"klassen\">" % (" class=\"fehlt\"" if "f" in fehlt else "") + "".join(
            '<label class="wahlkarte"><input type="radio" name="f" value="%d"%s>%s<b>%s</b></label>' % (
                nr, " checked" if v.get("f") == str(nr) else "", motiv(KLASSEN_MOTIV[name]), html.escape(name))
            for nr, name in KLASSEN.items()) + "</div></fieldset>")
        teile.append("<fieldset%s><legend>Dein Volk</legend><div class=\"voelker\">" % (" class=\"fehlt\"" if "volk" in fehlt else "") + "".join(
            '<label class="wahlkarte"><input type="radio" name="volk" value="%d"%s>%s<b>%s</b></label>' % (
                nr, " checked" if v.get("volk") == str(nr) else "", motiv(VOELKER_MOTIV[nr]), html.escape(name))
            for nr, name in VOELKER.items()) + "</div></fieldset>")
    elif m["art"] == "station" and m["n"] == 6:
        i = m["runde"]
        zug = ZUEGE[i - 1]
        titel = "Runde %d von 4 · %s" % (i, BASIS["a"][i - 1])
        if i == 1:
            teile.insert(0, spurenblock(m))
        optionen = "".join(handlung_radio(i, j, zug, m.get("eig"), v) for j in range(3))
        teile.append('<fieldset%s><legend>Was tust du?</legend><p><em>%s</em></p>%s</fieldset>' % (
            ' class="fehlt"' if "e" in fehlt else "", html.escape(zug["ankuendigung"]), optionen))
        if i == 1:
            teile.append('<label>Schlosscode der Ausrüstungstruhe (freiwillig)'
                         '<input type="text" name="k" maxlength="5" autocomplete="off" value="%s"></label>' % html.escape(v.get("k", "")))
    elif m["art"] == "station":
        n = m["n"]
        titel = "Station %d · %s" % (n, STATIONSNAMEN[n])
        teile.append(spurenblock(m))
        if auswahl(gruppe, n):
            teile.append(tafel(n, gruppe, v))
        if n in ENTSCHEIDUNGEN:
            kopf, figur, einl, opt = ENTSCHEIDUNGEN[n]
            kopf = kopf + " · " + m["story"][figur]
            einleitung = m["story"][einl]
            if n == 3 and m["story"].get("gnom"):
                opt = (*opt[:2], "Ich lasse den Ring im Buch, gestehe den Schaden am Tor und bitte Brockelbock, mitzukommen.")
            teile.append('<fieldset%s><legend>%s</legend><p><em>%s</em></p>%s</fieldset>' % (
                ' class="fehlt"' if "w" in fehlt else "", html.escape(kopf), html.escape(einleitung),
                "".join(_radio("w", "ABC"[j], o, v, voraussetzung(n, j, m.get("eig"))) for j, o in enumerate(opt))))
    else:
        return ""
    titel = "Gruppe " + gruppe + " · " + titel
    return ('<div class="kasten"><h2>%s</h2><form method="post" action="/" autocomplete="off">'
            '<input type="hidden" name="schritt" value="2"><input type="hidden" name="code" value="%s">'
            '<input type="hidden" name="tan" value="%s">%s'
            '<button type="submit">Absenden</button> %s</form>'
            '<p class="klein">Startcode und TAN deiner Karte gelten für die ganze Prüfung.</p></div>'
            % (titel, html.escape(code), html.escape(tan),
               ('<div class="hinweis" role="alert"><b>Noch nicht abgeschickt.</b> %s</div>' % html.escape(hinweis) if hinweis else "")
               + "".join(teile), ABMELDEN))


def fehlende_felder(m, f):
    """Felder der Maske, die noch nichts enthalten (Kurzbezeichnungen der Formularfelder)."""
    def leer(name):
        return not f.get(name, [""])[0].strip()
    if m["art"] == "start":
        return [k for k in ("s", "g", "i", "c", "f", "volk") if leer(k)]
    if m["art"] == "station" and m.get("n") in ENTSCHEIDUNGEN and leer("w"):
        return ["w"]
    if m["art"] == "station" and m.get("n") == 6 and leer("e%d" % m["runde"]):
        return ["e"]
    return []


def fehlt_text(m, fehlt):
    if m["art"] == "start":
        namen = {"s": "Stärke", "g": "Geschicklichkeit", "i": "Intelligenz", "c": "Charisma", "f": "die Klasse", "volk": "das Volk"}
        teile = [namen[k] for k in fehlt]
        liste = teile[0] if len(teile) == 1 else ", ".join(teile[:-1]) + " und " + teile[-1]
        return "Es fehlt noch: %s. Die markierten Felder sind offen." % liste
    if m.get("n") == 6:
        return "Wähle noch eine Handlung für diesen Angriff."
    return "Wähle noch, wie du vorgehst (A, B oder C). Das markierte Feld ist offen."


def text_aus_feldern(m, f):
    """Setzt die Felder der Maske zu der Eingabe zusammen, die die Spiellogik erwartet."""
    def w(name):
        return f.get(name, [""])[0].strip()
    if m["art"] == "start":
        felder = [w(k) for k in ("s", "g", "i", "c", "f", "volk")]
        return " ".join(felder) if all(felder) else ""
    if m["art"] != "station":
        return ""
    n = m["n"]
    if n == 6:
        nr = m["runde"]
        antwort = w(f"e{nr}")
        if antwort not in ("A", "B", "C"):
            return ""
        return f"{nr}{antwort}" + ("K:" + w("k") if w("k") else "")
    teile = []
    if auswahl(m["gruppe"], n):
        teile.append("S%d" % len({x for x in f.get("a", []) if x.isdigit()}))
    if n in ENTSCHEIDUNGEN:
        teile.append(w("w"))
    return " ".join(t for t in teile if t)


ABMELDEZEIT = '<meta http-equiv="refresh" content="180;url=/abmelden">'


def lockwert(felder, name, laenge=3):
    """Ein Wert aus den Fächern seines Schlosses oder aus dem verborgenen Feld."""
    if name in felder:
        return felder[name][0].strip().upper()
    return "".join(felder.get("%s%d" % (name, i), [""])[0].strip().upper() for i in range(1, laenge + 1))


# Knicke der Gänge zwischen den markierten Räumen, in Tausendsteln der Karte.
WEG = ["M694 207V375H638Q572 377 523 305", "Q460 490 274 520L262 568",
       "L272 476V306L259 171", "L280 470V640H445V616", "V643H274V714", "V644H106V805H140V849"]


def weg_html(ort):
    return '<path class="weg" pathLength="1" d="%s"/>' % "".join(WEG[:ort]) if ort else ""


def karte_html(info):
    """Karte mit dem Weg bis hierher und dem aktuellen Standort."""
    ort = info["ort"] if info else 0
    punkte = []
    for i in range(ort):
        _, fx, fy = ORTE[i]
        x, y = fx * 1000, fy * 1000
        punkte.append('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#111" stroke="#fff" stroke-width="3"/>'
                      % (x, y - 15, x + 15, y, x, y + 15, x - 15, y))
    name, fx, fy = ORTE[ort]
    x, y = fx * 1000, fy * 1000
    marker = ('<circle class="pulse" cx="%.1f" cy="%.1f" r="32" fill="none" stroke="#9b1c1c" stroke-width="6"/>'
              '<circle cx="%.1f" cy="%.1f" r="28" fill="#9b1c1c" stroke="#fff" stroke-width="4"/>'
              '<circle cx="%.1f" cy="%.1f" r="7.5" fill="#fff"/>'
              '<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#fff"/>'
              % (x, y, x, y, x, y - 10, x, y - 2, x - 12, y + 16, x + 12, y + 16))
    svg = ('<svg viewBox="0 0 1000 1000" id="kartenueberlagerung" aria-hidden="true">'
           '%s%s</svg>' % (weg_html(ort) + "".join(punkte), marker))
    if ort == 0:
        text = "Du stehst am <b>Eingang</b>: Treppenhalle."
    elif info and info["fertig"]:
        text = "Deine Prüfung vor der <b>Schatzkammer</b> ist beendet."
    else:
        text = "<b>Station %d · %s</b> – Markiere auf deiner Karte die %d im Raum <b>%s</b>." % (
            ort, STATIONSNAMEN[ort], ort, name)
    return ('<div class="kasten"><h2>Karte des Dungeons</h2><div class="karte" id="karte">'
            '<img src="/karte.jpg" alt="Karte des Dungeons" width="1200" height="1200">%s</div>'
            '<p class="ortzeile" id="ortzeile">%s</p></div>' % (svg, text))


def _wert(zahl):
    return ("+%d" % zahl) if zahl > 0 else ("−%d" % -zahl if zahl < 0 else "0")


def verlauf_text(z):
    """Kurzer Überblick für die Lehrkraft: Held, Wege an den Stationen, Fackelfehler, Ausrüstung, Kampf."""
    if not z.get("start"):
        return "Noch kein Held angelegt."
    wahl, proben, natur = z.get("wahl", {}), z.get("proben", {}), z.get("natur", {})
    eig = ", ".join("%s %s" % (name, _wert(w)) for name, w in zip(EIGENSCHAFTEN, z["eig"]))
    zeilen = ["%s-%s (%s)" % (VOELKER[z["volk"]], KLASSEN[z["klasse"]], eig)]

    def wurf(n):
        return {1: " (natürliche 1)", 20: " (natürliche 20)"}.get(natur.get(n), "")
    if "1" in wahl:
        tor = {"A": "höflich um Durchlass gebeten, Siegel erhalten",
               "B": "Tor aufgestemmt (+1 Schaden)",
               "C": "Rätsel gestellt: " + ("gelungen, Siegel und Schutzrune" if proben.get("1") else "misslungen")}[wahl["1"]]
        zeilen.append("Tor: " + tor + wurf("1"))
    if "3" in wahl:
        edda = "Brockelbock gewonnen" if wahl["3"] == "C" and wahl.get("1") == "B" else "Edda um Beistand gebeten"
        zeilen.append("Archiv: " + {"A": "Ring zu Eddas Tochter gebracht (Geistersegen)",
                                    "B": "Ring selbst angesteckt (+3 Schaden, −4 Trefferpunkte)", "C": edda}[wahl["3"]])
    if z["station"] >= 5:
        zeilen.append("Fallenkammer geschafft")
    if "5" in wahl:
        zeilen.append("Drache: " + {"A": "beim Sortieren geholfen (sicherer erster Angriff)", "B": "verhandelt (Schaden −1 je Treffer)",
                                    "C": "Armdrücken " + ("gewonnen" if proben.get("5") else "verloren")}[wahl["5"]] + wurf("5"))
    if z.get("gefallen"):
        zeilen.append("Fackelfehler: " + ", ".join("Station %s (um %d)" % (k, v) for k, v in sorted(z["gefallen"].items())))
    else:
        if z["station"] >= 2:
            zeilen.append("Fackeln bisher ohne Fehler")
    zuege = z.get("zuege")
    if zuege:
        zeilen.append("Endkampf: " + ", ".join("Runde %d: %s%s" % (i, HANDLUNGEN[st], "" if ok else " ✗") for i, (st, ok) in enumerate(zuege, 1)))
    if z.get("ergebnis"):
        zeilen.append(z["ergebnis"])
    zeilen.append("Trefferpunkte %d/%d" % (z["hp"], z["hp_max"]))
    return "\n".join(zeilen)


def gegenstaende_html(z):
    """Gegenstände mit der Wirkung als Tooltip."""
    if not z.get("items"):
        return "–"
    return ", ".join('<span class="tipp" tabindex="0" title="%s">%s</span>' % (html.escape(GEGENSTAENDE[i][1]), html.escape(GEGENSTAENDE[i][0]))
                     for i in z["items"])


def erfolge_html(z):
    """Gesammelte Erfolge als aufklappbare Liste mit Beschreibung."""
    if not z.get("start"):
        return "<td>–</td>"
    fund = sammlung(z)
    if not fund:
        return "<td>0</td>"
    liste = "".join("<li><b>%s</b> <span class='klein'>(%s)</span> %s</li>" % (
        html.escape(SIEGEL[k][0]), STUFEN[stufe(k)], html.escape(SIEGEL[k][1])) for k in fund)
    return "<td><details><summary>%d</summary><ul class='erfolgsliste'>%s</ul></details></td>" % (len(fund), liste)


def _balken(titel, zaehler, gesamt, reihenfolge=None, hinweis=""):
    """Eine kleine Verteilung als Zeilen mit Balken."""
    def prozent(n):
        basis = gesamt.get(n, 0) if isinstance(gesamt, dict) else gesamt
        return round(100 * zaehler.get(n, 0) / basis) if basis else 0

    namen = reihenfolge or [k for k, _ in zaehler.most_common()]
    zeilen = "".join(
        '<tr><td>%s</td><td class="zahl">%d</td><td><span class="bal" style="width:%d%%"></span></td></tr>' % (
            html.escape(str(n)), zaehler.get(n, 0), prozent(n))
        for n in namen)
    return '<div class="verteilung"><h3>%s</h3><table>%s</table>%s</div>' % (
        html.escape(titel), zeilen, '<p class="klein">%s</p>' % html.escape(hinweis) if hinweis else "")


def uebersicht_html(kampagne, stand=None):
    """Auswertung über alle Karten: Klassen, Völker, Eigenschaften, Wege, Fackelfehler, Ausrüstung, Endkampf, Erfolge."""
    from collections import Counter
    if stand is None:
        stand = kampagne.uebersicht()
    spieler = [z for w, _, z in stand if z["start"] and w not in kampagne.testcodes]
    n = len(spieler)
    if not n:
        return ""
    stationen = Counter("fertig" if z["fertig"] else ("Endkampf" if z["station"] == 6 else "Station %d" % z["station"]) for z in spieler)
    teile = [_balken("Stand", stationen, n, [k for k in ("Station 1", "Station 2", "Station 3", "Station 4", "Station 5", "Endkampf", "fertig")])]
    teile.append(_balken("Klassen", Counter(KLASSEN[z["klasse"]] for z in spieler), n, list(KLASSEN.values())))
    teile.append(_balken("Völker", Counter(VOELKER[z["volk"]] for z in spieler), n, list(VOELKER.values())))
    for i, name in enumerate(EIGENSCHAFTEN):
        teile.append(_balken(name, Counter(_wert(z["eig"][i]) for z in spieler), n, ["+2", "+1", "−1", "−2"]))
    tor = Counter()
    for z in spieler:
        w = z.get("wahl", {}).get("1")
        if w:
            tor[{"A": "A höflich bitten", "B": "B aufstemmen", "C": "C Rätsel stellen"}[w]] += 1
    teile.append(_balken("Tor", tor, sum(tor.values()), ["A höflich bitten", "B aufstemmen", "C Rätsel stellen"],
                         "Rätsel gelungen: %d von %d" % (sum(1 for z in spieler if z.get("proben", {}).get("1")),
                                                       sum(1 for z in spieler if z.get("wahl", {}).get("1") == "C"))))
    archiv = Counter()
    for z in spieler:
        w = z.get("wahl", {}).get("3")
        if w:
            archiv[{"A": "A Ring zur Tochter", "B": "B Ring selbst anstecken", "C": "C Beistand erbitten"}[w]] += 1
    teile.append(_balken("Archiv", archiv, sum(archiv.values()), ["A Ring zur Tochter", "B Ring selbst anstecken", "C Beistand erbitten"]))
    drache = Counter()
    for z in spieler:
        w = z.get("wahl", {}).get("5")
        if w:
            drache[{"A": "A Sortieren helfen", "B": "B Verhandeln", "C": "C Armdrücken"}[w]] += 1
    teile.append(_balken("Drache", drache, sum(drache.values()), ["A Sortieren helfen", "B Verhandeln", "C Armdrücken"],
                         "Armdrücken gewonnen: %d von %d" % (sum(1 for z in spieler if z.get("proben", {}).get("5")),
                                                            sum(1 for z in spieler if z.get("wahl", {}).get("5") == "C"))))
    fehler = Counter()
    durch = Counter()
    for z in spieler:
        for st in range(1, 6):
            if z["station"] > st:
                durch["Station %d" % st] += 1
                if str(st) in z.get("gefallen", {}):
                    fehler["Station %d" % st] += 1
    fz = _balken("Fackelfehler (Karten mit Falle)", fehler, durch, ["Station %d" % i for i in range(1, 6)],
                 "Von den Karten, die die Station abgeschlossen haben: " + ", ".join(
                     "%d/%d" % (fehler.get("Station %d" % i, 0), durch.get("Station %d" % i, 0)) for i in range(1, 6)))
    teile.append(fz)
    gegen = Counter(GEGENSTAENDE[i][0] for z in spieler for i in set(z["items"]))
    teile.append(_balken("Gegenstände (Karten, die sie haben)", gegen, n))
    zuege = Counter(HANDLUNGEN[st] for z in spieler for st, _ in z.get("zuege", []))
    ergebnis = Counter(z["ergebnis"].split(":")[0] for z in spieler if z["fertig"])
    if zuege or ergebnis:
        teile.append(_balken("Endkampf: Handlungen", zuege, sum(zuege.values()), list(HANDLUNGEN)))
        teile.append(_balken("Endkampf: Ausgang", ergebnis, sum(ergebnis.values()), ["Sieg", "Unentschieden", "Niederlage"]))
    erf = Counter(k for z in spieler for k in sammlung(z))
    top = Counter({SIEGEL[k][0]: v for k, v in erf.most_common(8)})
    teile.append(_balken("Häufigste Erfolge", top, n, hinweis="Insgesamt %d Erfolge auf %d Karten (im Mittel %.1f)." % (
        sum(erf.values()), n, sum(erf.values()) / n)))
    return ("<div class='kasten'><h2>Übersicht über %d Karten</h2><p class='klein'>Ohne Testcodes; je Karte der aktuelle Stand.</p>"
            "<div class='verteilungen'>%s</div></div>" % (n, "".join(teile)))


def zusatzfelder(z):
    """Gewählte Handlungen im Endkampf, etwa „A B C“ (Angriff, Deckung, List)."""
    if not z.get("zuege"):
        return "<td>–</td>"
    return "<td>%s</td>" % " ".join("ABC"[stil] + ("" if ok else "✗") for stil, ok in z["zuege"])


MEDAILLENFARBE = ("#dba851", "#a9c4dc", "#c79be0", "#ffcf3d")


def medaille(key):
    gravur = SIEGEL[key][2]
    farbe = MEDAILLENFARBE[stufe(key)]
    return (f'<svg viewBox="0 0 48 52" aria-hidden="true">'
            '<path fill="#87241f" stroke="#591516" d="M11 29L5 50L14 46L20 51L25 32L29 51L35 46L44 50L37 29Z"/>'
            f'<path fill="{farbe}" stroke="#4c3019" stroke-width="1.5" d="M24 1L31 5L39 7L42 15L46 23L42 31L39 38L31 40L24 44L17 40L9 38L6 31L2 23L6 15L9 7L17 5Z"/>'
            '<circle cx="24" cy="22.5" r="17.5" fill="#38241d" stroke="#ffe3a0" stroke-width="1.6"/>'
            f'<path transform="translate(10 8.5) scale(1.17)" d="{gravur}" fill="none" stroke="#ffe7ad" '
            'stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def abzeichen(key):
    titel, grund, _ = SIEGEL[key]
    art = stufe(key)
    return (f'<article class="siegel s{art}">{medaille(key)}'
            f'<div><strong>{html.escape(titel)}</strong><em>{STUFEN[art].capitalize()}</em>'
            f'<small>{html.escape(grund)}</small>'
            f'<small class="lohn">Belohnung: {html.escape(belohnung(key))}</small></div></article>')


def popups(neu, verzoegerung=0.7):
    """Neue Erfolge als kleine Karten, die am Rand aufploppen und von selbst wieder verschwinden."""
    if not neu:
        return ""
    karten = ""
    for i, key in enumerate(neu):
        titel = html.escape(SIEGEL[key][0])
        art = stufe(key)
        karten += (f'<aside class="popup s{art}" style="--d:{verzoegerung + 1.1 * i:.1f}s" aria-label="Erfolg: {titel}">'
                   f'{medaille(key)}<div><span>Erfolg · {STUFEN[art].capitalize()}</span><strong>{titel}</strong></div>'
                   '<i class="funke a"></i><i class="funke b"></i><i class="funke c"></i></aside>')
    return f'<div class="popups" role="status" aria-live="polite">{karten}</div>'


def erfolgsbuch(info, *, offen=False):
    fund = info["erfolge"]
    if not fund:
        return '<p class="klein">Am Tor beginnt deine Sammlung. Erfolge zählen nur für die Geschichte.</p>'
    liste = '<div class="sammlung">' + "".join(map(abzeichen, fund)) + '</div>'
    titel = f'Deine Erfolge ({len(fund)})'
    if offen:
        return f'<section class="kasten"><h2>{titel}</h2>{liste}</section>'
    return f'<details class="buch"><summary>{titel}</summary>{liste}</details>'


def held_html(info):
    if not info or not info["start"]:
        return ""
    items = ", ".join(info["items"]) or "keine"
    gefahr = "gefahr" if info["hp"] * 4 < info["hp_max"] else ""
    return (f'<div class="kasten {gefahr}"><h2>Dein Held</h2>'
            + balken("Trefferpunkte", info["hp"], info["hp_max"], info["hp"])
            + '<dl class="held"><dt>Schaden</dt><dd>%d</dd>'
            '<dt>Klasse</dt><dd>%s</dd><dt>Volk</dt><dd>%s</dd><dt>Ausrüstung und Begleitung</dt><dd>%s</dd></dl></div>'
            % (info["schaden"], html.escape(info["klasse"]), html.escape(info["volk"]), html.escape(items))
            + (erfolgsbuch(info) if not info["fertig"] else ""))


SZENEN = ("feuer", "klaue", "schweif", "stoss")
ENDEN = {"Sieg": "sieg", "Niederlage": "niederlage", "Unentschieden": "remis"}
# Kleine Federzeichnungen für die Aktionen, unabhängig von installierten Symbolschriften.
FINALE = {
    "Paladin": ("Licht des Ordens", "M50 3L59 36L88 21L66 46L98 50L66 56L85 81L58 65L50 98L42 65L15 81L34 56L2 50L34 46L12 21L41 36Z"),
    "Waldläufer": ("Meisterschuss", "M9 10Q91 9 90 91L9 10M12 88L92 8M69 10L92 8L90 31M7 72L12 88L28 93"),
    "Magier": ("Sternenfeuer", "M50 2L58 34 85 14 67 42 98 50 66 58 86 87 58 67 50 98 42 66 13 87 34 58 2 50 34 42 13 13 42 34Z"),
    "Dieb": ("Stich aus dem Schatten", "M6 85L27 64 16 53 21 48 32 59 72 12 96 4 87 27 41 68 52 79 47 84 36 73 15 94ZM36 64L92 8"),
    "Krieger": ("Schildstoß", "M50 4L91 18Q93 73 50 96Q7 73 9 18ZM50 14L81 25Q80 66 50 84Q20 66 19 25ZM49 26L56 42 71 46 56 52 50 69 44 52 29 46 44 42Z"),
    "Barbar": ("Sprung auf den Rücken", "M23 95L56 32 65 37 32 98ZM36 4Q51 19 70 17L94 35Q95 56 77 69L48 39 15 34Q33 22 36 4ZM41 17L70 37"),
    "Barde": ("Schlussakkord", "M25 25L86 6V67C86 84 55 88 55 73Q55 60 79 60V28L32 43V81C32 98 2 100 2 86Q2 73 25 74ZM36 16L38 4M15 23L6 15M9 46H1"),
}
# Zeichen für die Klassen im Heldenbogen: jede Klasse hat ein eigenes Motiv.
KLASSEN_MOTIV = {
    "Magier": "M52 5C56 28 66 48 76 62H24C36 46 46 26 52 5ZM52 28L55 36H63L57 41L59 49L52 44L45 49L47 41L41 36H49ZM8 68H92C92 84 72 90 50 90S8 84 8 68Z",
    "Dieb": "M50 5C26 5 14 30 20 54L8 95H92L80 55C86 30 74 5 50 5ZM50 28C36 28 30 44 36 58C40 66 60 66 64 58C70 44 64 28 50 28ZM38 44H46V50H38ZM54 44H62V50H54Z",
    "Krieger": "M50 3L58 14V62H42V14ZM26 64H74V72H26ZM45 74H55V90H45ZM41 91H59V97H41Z",
    "Barbar": FINALE["Barbar"][1],
    "Barde": FINALE["Barde"][1],
    "Paladin": "M50 4L91 18Q93 73 50 96Q7 73 9 18ZM45 24H55V40H71V50H55V76H45V50H29V40H45Z",
    "Waldläufer": FINALE["Waldläufer"][1],
}
# Zeichen für die Völker: Kopf, Helm mit Bart, Kopf mit langen Ohren.
VOELKER_MOTIV = {
    1: "M50 8C38 8 31 18 31 30C31 43 39 54 50 54C61 54 69 43 69 30C69 18 62 8 50 8ZM16 94C16 70 32 60 50 60C68 60 84 70 84 94Z",
    2: "M24 44C24 20 36 6 50 6C64 6 76 20 76 44ZM20 48H80V56H20ZM26 60H74C78 84 66 96 50 96C34 96 22 84 26 60ZM42 76H58V82H42Z",
    3: "M50 8C38 8 33 20 33 32L8 18L26 46C31 56 40 62 50 62C60 62 69 56 74 46L92 18L67 32C67 20 62 8 50 8ZM18 94C18 72 32 68 50 68C68 68 82 72 82 94Z",
}
SYMBOLE = {
    "Brockelbock": "M9 33L29 10 87 49 69 75 45 58 22 96 10 87 35 50Z M25 15L15 30M80 48L65 67",
    "Edda": "M9 90Q22 73 19 40C17 2 75 -5 79 35Q80 68 94 82L71 73 61 94 42 75 29 90 25 77ZM33 32q8 -11 9 5t-9 -5M58 31q9 -11 8 5t-8 -5M38 52Q49 65 62 49",
    "Seil": "M10 80Q95 64 86 27C74 -10 3 12 19 52C27 71 83 63 78 30C74 5 10 16 29 46Q48 63 62 39L90 91 79 95 50 50 15 90Z",
    "Holzschild": FINALE["Krieger"][1],
    "Heiltrank": "M35 5H65V15H59V31C105 55 79 94 50 94S-5 55 41 31V15H35ZM45 46H55V58H68V68H55V81H45V68H32V58H45Z",
    "Ring": "M26 33L17 16 34 3H66L83 16 74 33A37 37 0 1 1 26 33ZM50 41A22 22 0 1 0 51 41ZM18 16H82M34 4L49 32 66 4",
}


def motiv(pfad):
    return (f'<svg viewBox="0 0 100 100" aria-hidden="true"><path d="{pfad}" fill="currentColor" '
            'stroke="#231a11" stroke-linejoin="round" stroke-width="3" fill-rule="evenodd"/></svg>')


def balken(name, hp, maximum, vorher):
    kritisch = "kritisch" if hp * 4 < maximum else ""
    return (f'<div class="leben">{name} <span>{hp}/{maximum}</span><div class="{kritisch}">'
            f'<i style="--hp:{100*hp/maximum:.2f}%;--alt:{100*vorher/maximum:.2f}%"></i></div></div>')


def arena(info, runde, rueckblick=False, ende=""):
    bild = ENDEN[ende] if ende else SZENEN[runde - 1]
    titel = ende or f'Runde {runde} von 4 – {BASIS["a"][runde-1]}'
    if not ende:
        titel = ("Panzerung" if runde <= 2 else "Entscheidung") + " · " + titel
    hp, boss = info["hp"], info["boss"]
    alt = info["vorher"] if rueckblick else (hp, boss)
    gefahr = "gefahr" if hp * 4 < info["hp_max"] and not ende else ""
    treffer = "getroffen" if alt != [hp, boss] and rueckblick else ""
    aktion = effekte = ""
    if rueckblick and alt[1] > boss:
        aktion += f'<b class="schaden rechts">−{alt[1]-boss}</b>'
    if rueckblick and alt[0] > hp:
        aktion += f'<b class="schaden links">−{alt[0]-hp}</b>'
    if ende == "Sieg":
        name, symbol = FINALE[info["klasse"]]
        aktion = f'<div class="aktion {info["klasse"].lower()}" aria-hidden="true"><span>{motiv(symbol)}</span></div>'
        effekte = f'<strong>{info["klasse"]} – {name}</strong>'
    elif rueckblick:
        for effekt in info["effekte"]:
            art = "ring" if effekt.startswith("Ring") else ""
            name = effekt.split()[0]
            icon = motiv(SYMBOLE[name]) if name in SYMBOLE else ""
            if name == "Edda":
                aktion += f'<div class="geist">{icon}</div>'
            effekte += f'<span class="effekt {art}">{icon}{html.escape(effekt)}</span>'
    schutz = ""
    if not ende and runde <= 2:
        schutz = (f'<p>Panzerung {max(0, boss - 16)}/16 · Wirth schützt dich bis Runde 3. '
                  'Siebelzahns Flügelschlag kann in Runde 3 bis zu 6 Punkte des vorgemerkten Schadens abfangen.</p>')
    return (f'<section class="kasten {gefahr}"><h2>{titel}</h2><div class="schauplatz {treffer}">'
            f'<img src="/{bild}.svg" alt="{titel}">{aktion}</div><div class="balken">'
            + balken("Du", hp, info["hp_max"], alt[0]) + balken("Siebelzahn", boss, 32, alt[1])
            + f'</div>{schutz}{effekte}</section>')


def kampfseite(m, info, tan, code, zeilen=(), felder=None, neu=()):
    """Erst die Auflösung, dann die nächste Handlung. Ohne JS bleiben beide sichtbar."""
    werte = {k: v[0] for k, v in (felder or {}).items() if v}
    runde = info["runde"]
    ende = zeilen[0].split(":")[0] if zeilen and info["fertig"] else ""
    angenommen = bool(ende or (zeilen and zeilen[0].startswith("Angriff ")))
    ausgabe = ""
    if angenommen:
        i = next(i for i, z in enumerate(zeilen) if z.startswith("Angriff "))
        bericht = rueckmeldung_html(zeilen[i+1:len(zeilen)-bool(ende)])
        weiter = "Ausgang zeigen" if ende else "Nächster Angriff"
        ueberschrift = "Was geschieht"
        ausgabe = ('<div class="buehne" id="bericht">' + arena(info, runde, True)
                   + f'<div class="kasten ausgabe"><h2>{ueberschrift}</h2>{bericht}'
                   f'<button type="button" hidden id="weiter">{weiter}</button></div></div>')
    if ende:
        text = "".join(absatz(z) for z in zeilen[1:i])
        # Links Bild und Epilog, rechts die Erfolge.
        inhalt = ('<div class="spalte">' + arena(info, runde, ende=ende)
                  + f'<div class="kasten ausgabe"><h2>Dein Epilog</h2>{text}'
                  f'<p><b>{html.escape(zeilen[-1])}</b></p></div>' + ABMELDEN + '</div>'
                  '<div class="spalte">' + erfolgsbuch(info, offen=True) + '</div>')
    else:
        fehler = "" if angenommen else "".join(f'<p class="nok">{html.escape(z)}</p>' for z in zeilen)
        inhalt = arena(info, m["runde"]) + '<div>' + fehler + maskenformular(m, tan, code, werte) + '</div>'
    return (popups(neu) + ausgabe + '<div class="buehne" id="weiterlesen">' + inhalt + '</div>'
            '<details><summary>Heldenbogen, Erfolge und Karte</summary><div class="spalten">'
            + held_html(info) + karte_html(info) + '</div></details>'
            + """<script>
const weiter=document.getElementById('weiter');
if(weiter){
 const ziel=document.getElementById('weiterlesen');
 ziel.style.display='none';weiter.hidden=false;
 weiter.onclick=()=>{
  document.getElementById('bericht').remove();
  ziel.style.display='';ziel.tabIndex=-1;ziel.focus();window.scrollTo(0,0);
 };
}
</script>""")


def wuerfel_html(m, text):
    ziel, a, b = m.groups()
    auswahl = [a, b] if a else [ziel]
    wuerfel = ""
    for i, zahl in enumerate(auswahl):
        art = "verworfen" if i != auswahl.index(ziel) else {"20": "kritisch", "1": "patzer"}.get(zahl, "")
        wuerfel += (f'<svg class="{art}" viewBox="0 0 100 100" aria-label="W20 {zahl}">'
                    '<path fill="currentColor" d="M50 2L93 26V74L50 98 7 74V26Z"/>'
                    '<path fill="none" stroke="#fff9e8" stroke-width="1.4" d="M50 6L90 28V72L50 94 10 72V28Z'
                    'M10 28L50 19 90 28 81 72 50 94 19 72 10 28M50 6V19L81 72H19L50 19M10 72H19M81 72H90"/>'
                    f'<text class="zahl" x="50" y="65" text-anchor="middle" fill="white" style="font-size:26px">{zahl}</text></svg>')
    teile = re.split(r" · |(?= = )", text[m.end():].removeprefix(" · "))
    grund = teile.pop(0) if a else "W20"
    if a:
        grund += " – " + ("der zweite Wurf zählt" if grund.startswith("Siegel") else
                          "der höhere Wurf zählt" if grund.startswith("Vorteil") else "der niedrigere Wurf zählt")
    teile = [re.sub(r" gegen (\d+)$", r", nötig sind \1", t).replace(" -", " −") for t in teile]
    rechnung = " ".join(f'<span style="--nr:{i}">{html.escape(t)}</span>' for i, t in enumerate(["Wurf " + ziel, *teile]))
    rechnung = rechnung.replace('<span style="--nr:%d">' % len(teile), '<br><span style="--nr:%d">' % len(teile))
    return f'<div class="wurfplatz">{grund}<div class="wuerfel">{wuerfel}</div><div class="rechnung">{rechnung}</div></div>'


# Rückmeldung in Abschnitten: Ort, Geschichte, Ergebnis (je Zeile eine Wirkung), Weiter.
def _ergebnis_zeile(z):
    """(Marke, Klasse, Hauptsatz, Zusatz) einer Ergebniszeile oder None für Fließtext.

    Klassen: ok (geglückt), nok (Verlust, Fehler), gut (etwas erhalten), info (Hinweis).
    """
    w = re.match(r"Falle! Bei (.+?) stimmt die Anzahl der Fackeln nicht \(um (\d+) daneben\)", z)
    if w:
        return ("Falle", "nok", "Die Fackeln bei %s waren falsch: Du lagst um %s daneben." % w.groups(),
                "Geprüft wird nur einmal, eine Korrektur ist nicht möglich.")
    if z.startswith("Die Anzahl der Fackeln stimmt"):
        return "Richtig", "ok", "Die Fackeln stimmen.", "Du hast genau so viele entzündet, wie richtig angekreuzt sind."
    w = re.match(r"Du verlierst (\d+) Trefferpunkte?\.", z)
    if w:
        return "Verlust", "nok", "−%s Trefferpunkt%s" % (w[1], "" if w[1] == "1" else "e"), ""
    if z.startswith("Dein letzter Trefferpunkt"):
        return "Verschont", "gut", "Ein letzter Trefferpunkt bleibt dir.", "Er bleibt dir bis zum Endkampf erhalten."
    w = re.match(r"Du erhältst keinen (.+?)( aus dieser Falle)?\.", z)
    if w:
        return ("Kein Fund", "nok",
                ("Aus dieser Falle bekommst du keinen %s." if w[2] else "Du bekommst keinen %s.") % w[1], "")
    w = re.match(r"(Gegenstand|Begleiterin|Begleiter|Schutz): (.+?)(?: \((.*)\))?\.$", z)
    if w:
        marke = {"Gegenstand": "Erhalten"}.get(w[1], w[1])
        return marke, "gut", w[2], ("Wirkung: " + w[3]) if w[3] else ""
    w = re.match(r"Du triffst Siebelzahn für (\d+) Schaden\.", z)
    if w:
        return "Treffer", "ok", "Siebelzahn nimmt %s Schaden." % w[1], ""
    w = re.match(r"Siebelzahn trifft dich für (\d+) Schaden\.", z)
    if w:
        return "Getroffen", "nok", "Du nimmst %s Schaden." % w[1], ""
    w = re.match(r"(Edda|Brockelbock) hilft mit (\d+) Schaden\.", z)
    if w:
        return "Begleitung", "gut", "%s trifft mit %s Schaden." % (w[1], w[2]), ""
    if z.startswith(("Siebelzahns Angriff geht ins Leere", "Siebelzahns Angriff richtet bei dir nichts aus",
                     "Das Seil hält Siebelzahn fest", "Der Geistersegen blockt")):
        return "Abgewehrt", "ok", z, ""
    if z.startswith("Endkampf nach "):
        return "Bilanz", "info", z, ""
    if z.startswith("Panzerung gebrochen") or z.startswith("Wirths Schutz hält"):
        return "Hinweis", "info", z, ""
    w = re.match(r"Geschicklichkeit \+2: (.*)", z)
    if w:
        return "Geschick", "ok", w[1], ""
    w = re.match(r"Dein Schaden steigt um (\d+)\.", z)
    if w:
        return "Bonus", "gut", "Dein Schaden steigt um %s." % w[1], ""
    if z.startswith("Der Drache beginnt den Endkampf"):
        return "Vorteil", "gut", z, ""
    if z.startswith("Siebelzahn erwartet dich."):
        return "Als Nächstes", "info", "Siebelzahn erwartet dich.", z[len("Siebelzahn erwartet dich. "):]
    w = re.match(r"([A-ZÄÖÜ][a-zäöüß]+): (.+)", z)
    if w and w[1] not in ("Status", "Probe", "Station"):
        return w[1], "gut", w[2], ""
    return None


def rueckmeldung_html(rumpf):
    """Gliedert die Zeilen der Rückmeldung: Würfel, Ort, Geschichte, Ergebnis, Weiter."""
    wuerfel, kopf, geschichte, zeilen, weiter, rest = [], [], [], [], [], []
    for z in rumpf:
        w = re.match(r"Probe: W20 = (\d+)(?: \((\d+)/(\d+)\))?", z)
        if w:
            wuerfel.append(wuerfel_html(w, z))
        elif z.startswith(STIMMUNG):
            geschichte.append(absatz(z))
        elif z.startswith("Station ") and not kopf:
            kopf.append('<p class="kopf">%s</p>' % html.escape(z))
        elif z.startswith(("Weiter zu ", "Bei der nächsten Eingabe")):
            weiter.append(z)
        else:
            e = _ergebnis_zeile(z)
            if e:
                marke, klasse, haupt, zusatz = e
                zeilen.append('<li class="%s"><i class="abz" aria-hidden="true"></i><div><b class="marke">%s</b>'
                              '<span>%s</span>%s</div></li>' % (
                    klasse, html.escape(marke), html.escape(haupt),
                    '<small>%s</small>' % html.escape(zusatz) if zusatz else ""))
            else:
                klasse = ' class="ok"' if z.startswith("✔") else ' class="nok"' if z.startswith("✘") else ""
                rest.append("<p%s>%s</p>" % (klasse, html.escape(z)))
    teile = wuerfel + kopf
    if geschichte:
        teile.append('<div class="geschichte">%s</div>' % "".join(geschichte))
    if zeilen:
        teile.append('<ul class="ergebnis">%s</ul>' % "".join(zeilen))
    teile += rest
    if weiter:
        teile.append('<p class="weiter"><b>%s</b>%s</p>' % (
            html.escape(weiter[0].replace("Weiter zu ", "Weiter geht es mit ")),
            "".join(" <small>%s</small>" % html.escape(x) for x in weiter[1:])))
    return "".join(teile)


WUERFELSKRIPT = """<script>
const wurf=document.querySelector('.wuerfel');
if(wurf && !matchMedia('(prefers-reduced-motion: reduce)').matches){
 const zahlen=[...wurf.querySelectorAll('.zahl')],werte=zahlen.map(z=>z.textContent);
 const ausgabe=wurf.closest('.ausgabe'), platz=wurf.parentElement;
 const warten=[platz.querySelector('.rechnung'), ...ausgabe.querySelectorAll('p'),
               ...ausgabe.parentElement.children, ausgabe.parentElement.nextElementSibling]
               .filter(x=>x && x!==ausgabe);
 warten.forEach(x=>x.hidden=true);
 wurf.classList.add('rollt');
 const wechseln=()=>zahlen.forEach(z=>z.textContent=1+Math.floor(Math.random()*20));
 wechseln();
 const lauf=setInterval(wechseln,70);
 setTimeout(()=>{
  clearInterval(lauf);zahlen.forEach((z,i)=>z.textContent=werte[i]);
  wurf.classList.remove('rollt');ausgabe.classList.add('getroffen');
  warten[0].hidden=false;
  setTimeout(()=>warten.forEach(x=>x.hidden=false),900);
 },1450);
}
</script>"""


# Festes KDF-Profil. Der Server erhält nur Salt und Prüfwert.
HASH_PROFIL = "pbkdf2_sha256:600000"
HASH_LIMIT = threading.BoundedSemaphore(2)


def passwort_hash(passwort, salt=None):
    if not passwort:
        raise ValueError("Leeres Passwort")
    if salt is None:
        salt = secrets.token_bytes(16)
    wert = hashlib.pbkdf2_hmac("sha256", passwort, salt, 600_000)
    return f"{HASH_PROFIL}:{salt.hex()}:{wert.hex()}"


def passwort_stimmt(passwort, gespeichert):
    if not passwort or not re.fullmatch(HASH_PROFIL + r":[0-9a-f]{32}:[0-9a-f]{64}", gespeichert):
        return False
    salt = bytes.fromhex(gespeichert.split(":")[2])
    with HASH_LIMIT:
        return hmac.compare_digest(passwort_hash(passwort, salt), gespeichert)


def baue_handler(kampagne, lehrer_hash, plugin_token="", plugin_basis_url="",
                 plugin_name="Dungeonmaster-Klausur"):
    class Handler(BaseHTTPRequestHandler):
        def _client_ip(self):
            return self.client_address[0]

        def _senden(self, inhalt, refresh="", status=200, kopf=None, typ="text/html; charset=utf-8", roh=None):
            daten = roh if roh is not None else SEITE.format(inhalt=inhalt, refresh=refresh).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("Cache-Control", "public, max-age=86400" if typ == "image/jpeg" else "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("X-Content-Type-Options", "nosniff")
            for k, v in (kopf or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(daten)

        def _lehrer_erlaubt(self):
            if not lehrer_hash:
                return False
            auth = self.headers.get("Authorization", "")
            if not auth.startswith("Basic "):
                return False
            try:
                benutzer, _, passwort = base64.b64decode(auth[6:], validate=True).partition(b":")
            except Exception:
                return False
            return benutzer == b"lehrer" and passwort_stimmt(passwort, lehrer_hash)

        def _lehrerseite(self, meldung=""):
            def tan_spalte(wurzel, z):
                if z["fertig"]:
                    return "<td>–</td>"
                zeile = kampagne.zeile(z)
                return "<td><code>%s</code> <span class='klein'>(%s)</span></td>" % (kampagne.tan(wurzel, zeile), SPALTEN[zeile])
            zeilen = []
            stand = kampagne.uebersicht()
            for wurzel, code, z in stand:
                kennung = kampagne.gruppe(wurzel) + " · " + wurzel
                if not z["start"]:
                    zeilen.append("<tr><td><code>%s</code></td><td colspan=4>noch nicht gestartet</td>%s<td>–</td>%s</tr>" % (
                        kennung, zusatzfelder(z), tan_spalte(wurzel, z)))
                else:
                    status = "fertig" if z["fertig"] else (f"Endkampf · {z.get('runde', 0)}/4" if z["station"] == 6 else "Station %d" % z["station"])
                    kopf = "%s-%s" % (VOELKER[z["volk"]], KLASSEN[z["klasse"]])
                    zeilen.append('<tr><td><span class="tipp" tabindex="0" title="%s"><code>%s</code></span><br><span class="klein">%s</span></td>'
                                  "<td>%s</td><td>%d/%d</td><td>%d</td><td>%s</td>%s%s%s</tr>" % (
                        html.escape(verlauf_text(z)), kennung, html.escape(kopf), status, z["hp"], z["hp_max"], z["schaden"],
                        gegenstaende_html(z), zusatzfelder(z), erfolge_html(z), tan_spalte(wurzel, z)))
            klasse = rueckblick.zusammenfassen(kampagne, stand)
            inhalt = ("" if klasse.varianten else WIRTH_LEHRER) + rueckblick.uebersicht(klasse)
            if meldung:
                inhalt += "<div class='kasten ausgabe'><p class='ok'>%s</p></div>" % meldung
            if klasse.varianten:
                inhalt += ('<details id="statistik"><summary>Alle Statistiken und Stationen</summary>'
                           + uebersicht_html(kampagne, stand) + '</details>'
                           '<script>const details=document.getElementById("statistik");'
                           'details.open=sessionStorage.statistik==="1";'
                           'details.ontoggle=()=>sessionStorage.statistik=details.open?"1":"0"</script>')
            inhalt += ("<div class='kasten'><h2>Gruppen und Spielstände</h2><p>Maus über den Startcode: Verlauf des Helden. Maus über einen Gegenstand: Wirkung. Zahl bei „Erfolge“ anklicken: gesammelte Erfolge. Endkampf: A Angriff · B Deckung · C List · ✗ misslungen</p><div style='overflow-x:auto'><table><tr><th>Startcode</th><th>Stand</th><th>HP</th>"
                       "<th>Schaden</th><th>Gegenstände</th><th>Endkampf</th><th>Erfolge</th><th>Nächste TAN</th></tr>" + "".join(zeilen) + "</table></div>"
                       "<p class='klein'>Nach dem Startcode fragt der Dienst die TAN zum nächsten Teil. Jede Karte hat sieben TANs "
                       "(Start, Stationen 1 bis 5, Kampf); die Spalte zeigt die, die als Nächstes dran ist.</p></div>")
            if kampagne.testcodes:
                loesung = ["<tr><td>Start</td><td><code>1 2 -2 -1</code> mit Barbar und Mensch</td></tr>"]
                for n in (1, 2, 3, 4, 5):
                    quelle, _, richtig = auswahl("A", n)
                    text = "%d Fackeln (%s)" % (len(richtig), quelle)
                    if n in (1, 3, 5):
                        text += " und Wahl A"
                    loesung.append("<tr><td>Station %d</td><td>%s</td></tr>" % (n, text))
                loesung.append("<tr><td>Endkampf</td><td>Jede Runde eine Handlung wählen (A Angriff, B Deckung, C List)</td></tr>")
                knoepfe = "".join(
                    '<form method="post" action="/lehrer/reset" style="display:inline"><input type="hidden" name="code" value="%s">'
                    '<code style="font-size:1.4rem;letter-spacing:.2em">%s</code> <button type="submit">Zurücksetzen</button></form> '
                    % (c, c) for c in kampagne.testcodes)
                tans = "<tr><th>Startcode</th>" + "".join("<th>%s</th>" % s for s in SPALTEN) + "</tr>" + "".join(
                    "<tr><td><code>%s</code></td>%s</tr>" % (c, "".join("<td><code>%s</code></td>" % t for t in kampagne.tans(c)))
                    for c in kampagne.testcodes)
                inhalt += ("<div class='kasten'><h2>Testlauf für Gruppe A</h2>%s"
                           "<p class='klein'>Startcode und die sieben TANs zum Durchspielen:</p><table>%s</table>"
                           "<p class='klein'>Eingaben für den Testlauf:</p>"
                           "<table>%s</table></div>" % (knoepfe, tans, "".join(loesung)))
            return inhalt

        def _plugin_manifest(self):
            if not plugin_token:
                self._senden("<p>Nicht gefunden.</p>", status=404)
                return
            basis = plugin.basis_aus_host(self.headers.get("Host", ""), plugin_basis_url)
            self._senden("", typ="application/json",
                         roh=plugin.json_antwort(plugin.manifest(basis, plugin_name)))

        def _plugin_api(self, pfad):
            if not plugin_token:
                self._senden("<p>Nicht gefunden.</p>", status=404)
                return
            ip = self._client_ip()
            if _gesperrt(ip):
                self._senden("<p>Zu viele Fehlversuche, bitte warten.</p>", status=429)
                return
            if not plugin.token_stimmt(self.headers.get("Authorization", ""), plugin_token):
                _fehlversuch(ip)
                self._senden("<p>Anmeldung nötig.</p>", status=401)
                return
            if pfad == "/plugin/api/v1/status":
                daten = plugin.status(kampagne, plugin_name)
            elif pfad == "/plugin/api/v1/overview":
                daten = plugin.overview(kampagne)
            else:
                self._senden("<p>Nicht gefunden.</p>", status=404)
                return
            self._senden("", typ="application/json", roh=plugin.json_antwort(daten))

        def do_GET(self):
            pfad = urlparse(self.path)
            if pfad.path == "/healthz":
                self._senden("<p>ok</p>")
            elif pfad.path == "/.well-known/classroom-plugin.json":
                self._plugin_manifest()
            elif pfad.path.startswith("/plugin/api/v1/"):
                self._plugin_api(pfad.path)
            elif pfad.path in {f"/{name}.svg" for name in ("wirth", *SZENEN, *ENDEN.values())} or pfad.path == "/arena.css":
                typ = "text/css" if pfad.path.endswith(".css") else "image/svg+xml"
                self._senden("", typ=typ, roh=KARTE.with_name(pfad.path[1:]).read_bytes())
            elif pfad.path == "/karte.jpg":
                try:
                    self._senden("", typ="image/jpeg", roh=KARTE.read_bytes())
                except OSError:
                    self._senden("<p>Karte fehlt.</p>", status=404)
            elif pfad.path.startswith("/lehrer"):
                ip = self._client_ip()
                if _gesperrt(ip):
                    self._senden("<p>Zu viele Fehlversuche, bitte warten.</p>", status=429)
                    return
                if not self._lehrer_erlaubt():
                    _fehlversuch(ip)
                    self._senden("<p>Anmeldung nötig.</p>", status=401,
                                 kopf={"WWW-Authenticate": 'Basic realm="Lehrkraft"'})
                    return
                if pfad.path == "/lehrer/rueckblick":
                    self._senden("", roh=rueckblick.film(rueckblick.zusammenfassen(kampagne)))
                    return
                self._senden(self._lehrerseite(), '<meta http-equiv="refresh" content="15">')
            elif pfad.path == "/abmelden":
                self._senden("", status=303, kopf={"Location": "/?abgemeldet=1", "Clear-Site-Data": '"cache"'}, roh=b"")
            else:
                hinweis = ABGEMELDET if "abgemeldet" in parse_qs(pfad.query) else ""
                self._senden('<div class="spalten"><div>%s%s</div><div>%s</div></div>'
                             % (hinweis, FORMULAR, karte_html(None)))

        def do_POST(self):
            laenge = min(int(self.headers.get("Content-Length", 0)), 2000)
            felder = parse_qs(self.rfile.read(laenge).decode("utf-8"))
            if self.path.startswith("/lehrer/"):
                ip = self._client_ip()
                if _gesperrt(ip):
                    self._senden("<p>Zu viele Fehlversuche, bitte warten.</p>", status=429)
                    return
                if not self._lehrer_erlaubt():
                    _fehlversuch(ip)
                    self._senden("<p>Anmeldung nötig.</p>", status=401,
                                 kopf={"WWW-Authenticate": 'Basic realm="Lehrkraft"'})
                    return
                wurzel = felder.get("code", [""])[0].strip().upper()
                if self.path.startswith("/lehrer/reset"):
                    ok = kampagne.zuruecksetzen(wurzel)
                    meldung = "Testcode zurückgesetzt." if ok else "Unbekannter Testcode."
                else:
                    meldung = ""
                self._senden(self._lehrerseite(meldung))
                return
            tan = lockwert(felder, "tan")
            schritt = felder.get("schritt", [""])[0]
            if schritt != "2":
                wurzel = kampagne.karte(lockwert(felder, "code"))
                seite = lambda links: self._senden('<div class="spalten"><div>%s</div><div>%s</div></div>' % (links, karte_html(None)),
                                                   refresh=ABMELDEZEIT)
                if wurzel is None:
                    self._senden('<div class="spalten"><div><div class="kasten ausgabe"><p class="nok">'
                                 'Unbekannter Startcode. Prüfe die drei Zeichen deiner Karte.</p></div>%s</div><div>%s</div></div>'
                                 % (FORMULAR, karte_html(None)))
                    return
                code = kampagne.stand_code(wurzel)
                m = kampagne.maske(code) if code else {"art": "unbekannt"}
                info = kampagne.info(code)
                if m["art"] == "fertig":
                    self._senden('<div class="spalten"><div><div class="kasten ausgabe"><p class="ok">'
                                 'Deine Prüfung ist beendet.</p>%s</div></div><div>%s%s</div></div>'
                                 % (ABMELDEN, held_html(info), karte_html(info)), refresh=ABMELDEZEIT)
                    return
                if m["art"] not in ("start", "station"):
                    self._senden('<div class="spalten"><div><div class="kasten ausgabe"><p class="nok">'
                                 'Zu dieser Karte ist gerade nichts einzutragen.</p></div>%s</div><div>%s</div></div>'
                                 % (FORMULAR, karte_html(None)))
                    return
                if schritt != "tan":
                    # Schritt 1: Der Startcode nennt die Karte. Jetzt kommt die TAN zum nächsten Teil.
                    seite(tan_formular(kampagne, wurzel))
                    return
                # Schritt 1b: Die TAN muss zum Teil passen, der gerade dran ist.
                if tan != kampagne.tan_zu(code):
                    teil = kampagne.teil_von(code)
                    seite(tan_formular(kampagne, wurzel, "Falsche TAN. Prüfe die TAN für %s auf deiner Karte." % teil))
                    return
                if m.get("n") == 6:
                    self._senden(kampfseite(m, info, tan, code), refresh=ABMELDEZEIT)
                else:
                    self._senden('<div class="spalten"><div>%s</div><div>%s%s</div></div>' % (
                        maskenformular(m, tan, code), held_html(info), karte_html(info)),
                        refresh=ABMELDEZEIT)
                return
            # Schritt 2: die Werte zum offenen Teil. Code und TAN reisen verborgen mit.
            code = lockwert(felder, "code")
            wurzel = kampagne.wurzel_von(code)  # das verborgene Feld trägt den Kettencode, nicht den Startcode
            m = kampagne.maske(code) if code else {"art": "unbekannt"}
            if (wurzel is None or code is None or tan != kampagne.tan_zu(code)
                    or m["art"] in ("unbekannt", "benutzt", "fertig")):
                self._senden('<div class="spalten"><div><div class="kasten ausgabe"><p class="nok">'
                             'Diese Eingabe gilt nicht mehr. Melde dich mit deinem Startcode neu an.'
                             '</p>%s</div>%s</div><div>%s</div></div>'
                             % (ABMELDEN, FORMULAR, karte_html(None)))
                return
            vorher = (kampagne.info(code) or {}).get("erfolge", [])
            fehlt = fehlende_felder(m, felder)
            if fehlt:
                vorbelegt = {k: v[0] for k, v in felder.items() if v}
                vorbelegt["a"] = felder.get("a", [])
                info = kampagne.info(code)
                self._senden('<div class="spalten"><div>%s</div><div>%s</div></div>' % (
                    maskenformular(m, tan, code, vorbelegt, fehlt_text(m, fehlt), fehlt),
                    held_html(info) + karte_html(info)), refresh=ABMELDEZEIT)
                return
            zeilen, naechster = kampagne.eingabe(code, text_aus_feldern(m, felder), tan)
            status = zeilen[-1] if zeilen[-1].startswith("Status") else ""
            rumpf = zeilen[:-1] if status else zeilen
            ziel_code = kampagne.offener_code(wurzel) or code
            if m.get("n") == 6:
                weiter = kampagne.maske(ziel_code)
                if weiter.get("n") == 6 or rumpf[0].split(":")[0] in ENDEN:
                    info = kampagne.info(ziel_code)
                    neu = [k for k in info["erfolge"] if k not in vorher]
                    self._senden(kampfseite(weiter, info, tan, ziel_code, rumpf, felder, neu), refresh=ABMELDEZEIT)
                    return
            m2 = kampagne.maske(code)
            schlicht = all(not z.startswith((STIMMUNG, "Probe:")) for z in rumpf)
            if not naechster and schlicht and m2["art"] in ("start", "station"):
                # Reine Eingabefehler erscheinen direkt im Formular statt in einem eigenen Kasten.
                vorbelegt = {k: v[0] for k, v in felder.items() if v}
                vorbelegt["a"] = felder.get("a", [])
                info = kampagne.info(ziel_code)
                self._senden('<div class="spalten"><div>%s</div><div>%s</div></div>' % (
                    maskenformular(m2, tan, code, vorbelegt, " ".join(rumpf)), held_html(info) + karte_html(info)),
                    refresh=ABMELDEZEIT)
                return
            absaetze = rueckmeldung_html(rumpf)
            effekt = "getroffen" if any(z.startswith(("Falle!", "Du verlierst")) for z in rumpf) else ""
            links = f'<div class="kasten ausgabe {effekt}"><h2>Rückmeldung</h2>{absaetze}</div>'
            if naechster:
                links += UEBERGABE
            else:
                m2 = kampagne.maske(code)
                if m2["art"] in ("start", "station"):
                    vorbelegt = {k: v[0] for k, v in felder.items() if v}
                    vorbelegt["a"] = felder.get("a", [])
                    links += maskenformular(m2, tan, code, vorbelegt)
                else:
                    links += "<p>%s</p>" % ABMELDEN
            info = kampagne.info(ziel_code)
            neu = [k for k in info["erfolge"] if k not in vorher]
            rechts = held_html(info) + karte_html(info)
            wartezeit = 2.6 if any("Probe: W20" in z for z in rumpf) else 0.7  # erst nach dem Würfelwurf
            self._senden('<div class="spalten"><div>%s</div><div>%s</div></div>%s%s'
                         % (links, rechts, popups(neu, wartezeit), WUERFELSKRIPT), refresh=ABMELDEZEIT)

        def log_message(self, *args):
            pass

    return Handler


def main():
    anzahl = int(os.environ.get("CODE_ANZAHL", "32"))
    if not os.environ.get("CODE_SEED"):
        raise SystemExit("CODE_SEED fehlt: ohne festen Seed passen die Startcodes nicht zu den gedruckten Karten.")
    if not os.environ.get("TAN_GEHEIM"):
        raise SystemExit("TAN_GEHEIM fehlt: ohne Geheimnis wären alle TANs aus dem Startcode berechenbar.")
    seed = int(os.environ["CODE_SEED"])
    startcodes = neue_codes(anzahl, seed)
    testcodes = [c.strip().upper() for c in os.environ.get("LEHRER_CODE", "").split(",") if c.strip()]
    kampagne = Kampagne(os.environ.get("ZUSTAND", "zustand.json"), startcodes, testcodes,
                        os.environ["TAN_GEHEIM"])
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), baue_handler(
        kampagne, os.environ.get("LEHRER_PASSWORT_HASH", ""),
        os.environ.get("PLUGIN_API_TOKEN", ""),
        os.environ.get("PLUGIN_BASE_URL", ""),
        os.environ.get("PLUGIN_NAME", "Dungeonmaster-Klausur")))
    print("Dungeonmaster läuft auf Port %d mit %d Startcodes." % (port, len(startcodes)))
    server.serve_forever()


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--passwort-hash"]:
        from getpass import getpass
        print(passwort_hash(getpass("Lehrerpasswort: ").encode("utf-8")))
    else:
        main()
