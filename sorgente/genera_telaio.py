"""Genera il telaio del retino manta con le misure che servono.

Esempi (da questa cartella):
  python genera_telaio.py                       # misure standard 50 x 35 x 25 cm
  python genera_telaio.py --diametro 40         # bocca della rete tonda, diametro 40 cm
  python genera_telaio.py --circonferenza 126   # circonferenza della bocca della rete, in cm
  python genera_telaio.py --larghezza 55 --altezza 24 --lunghezza 30   # misure esterne in cm
  python genera_telaio.py --diametro 40 --piano 256 --tolleranza 29.2

Requisiti: Python 3.10+ e CadQuery  ->  pip install cadquery
I file escono nella cartella "output" accanto a "sorgente" (STL, STEP, assembly.json).
"""
import argparse, json, math, os, subprocess, sys

A = 40.0                 # lato manicotti: la rete gira attorno alle travi della bocca
RATIO = 210.0 / 460.0    # rapporto altezza/larghezza della bocca (come il modello standard)
E, TL = 70.0, 27.5

p = argparse.ArgumentParser(description="Genera i pezzi del telaio a incastro del retino manta")
g = p.add_mutually_exclusive_group()
g.add_argument("--diametro", type=float, help="diametro della bocca della rete, cm")
g.add_argument("--circonferenza", type=float, help="circonferenza della bocca della rete, cm")
p.add_argument("--larghezza", type=float, help="larghezza esterna del telaio, cm (default 50)")
p.add_argument("--altezza", type=float, help="altezza esterna del telaio, cm (default 25)")
p.add_argument("--lunghezza", type=float, default=35.0, help="lunghezza del telaio nel verso del traino, cm (default 35)")
p.add_argument("--piano", type=float, default=220.0, help="lato del piano della stampante, mm (default 220)")
p.add_argument("--tolleranza", type=float, default=29.4, help="lato del tenone in mm: più piccolo = incastro più lasco (default 29.4)")
p.add_argument("--out", help="cartella di uscita")
p.add_argument("--solo-calcolo", action="store_true", help="mostra le misure senza generare i file")
a = p.parse_args()

W, H, L = 500.0, 250.0, a.lunghezza * 10
if a.diametro or a.circonferenza:
    P = (a.circonferenza * 10) if a.circonferenza else math.pi * a.diametro * 10
    wc = P / (2 * (1 + RATIO)); hc = wc * RATIO           # rettangolo sull'asse delle travi
    W, H = round(wc + A), round(hc + A)
if a.larghezza: W = a.larghezza * 10
if a.altezza:   H = a.altezza * 10

LW = (W - 3 * E) / 2 + 2 * TL
LL = (L - 3 * E) / 2 + 2 * TL
LH = H - 2 * E + 2 * TL
err = []
if LW - 2 * TL < 10: err.append("larghezza troppo piccola (minimo 23 cm)")
if LL - 2 * TL < 10: err.append("lunghezza troppo piccola (minimo 23 cm)")
if LH - 2 * TL < 10: err.append("altezza troppo piccola (minimo 15 cm)")
if err: sys.exit("Errore: " + "; ".join(err))

maxp = max(LW, LL, LH)
print(f"""
Telaio: {W/10:.1f} x {L/10:.1f} x {H/10:.1f} cm  (larghezza x lunghezza x altezza, esterno)
Bocca utile (tra le travi): circa {(W-2*37)/10:.1f} x {(H-2*37)/10:.1f} cm
Perimetro su cui si fissa la rete (asse travi): {2*((W-A)+(H-A))/10:.1f} cm
Travi: W {LW:.1f} mm x8 | L {LL:.1f} mm x8 | H {LH:.1f} mm x4
""")
lim = a.piano - 10
if maxp > lim:
    diag = math.hypot(a.piano, a.piano) - 30
    msg = "si può stampare in diagonale sul piano" if maxp <= diag else "NON entra nel piano: aumenta il piano o riduci le misure"
    print(f"Attenzione: il pezzo più lungo è {maxp:.0f} mm, oltre {lim:.0f} mm: {msg}.")
if a.solo_calcolo: sys.exit(0)

here = os.path.dirname(os.path.abspath(__file__))
env = dict(os.environ)
env["TELAIO_PARAM"] = json.dumps({"W": W, "L": L, "H": H, "T": a.tolleranza})
if a.out: env["TELAIO_OUT"] = os.path.abspath(a.out)
print("Genero i pezzi e il telaio assemblato (1-3 minuti)...")
r = subprocess.run([sys.executable, os.path.join(here, "assembly.py")], env=env, cwd=here, capture_output=True, text=True)
print(r.stdout[-400:] if r.returncode == 0 else r.stderr[-2000:])
out = env.get("TELAIO_OUT", os.path.join(here, "..", "output"))
if r.returncode == 0:
    info = json.load(open(os.path.join(out, "info.json")))
    q = {"nodo_angolo": 8, "trave_larghezza": 8, "trave_lunghezza": 8, "trave_altezza": 4, "manicotto": 6,
         "manicotto_traino": 2, "perno": 40, "staffa_galleggiante": 4}
    kg = sum(info[k]["vol_cm3"] * n for k, n in q.items()) * 0.6 * 1.27 / 1000
    print(f"Fatto. File in: {os.path.abspath(out)}\nFilamento PETG stimato: circa {kg:.1f} kg")
