# Telaio del retino manta · versione a incastro stampata in 3D

Proposta di telaio modulare da provare in stampa (dicembre 2026). Sostituisce la versione in lamiera di alluminio: stesse misure esterne (500 × 350 × 250 mm), ma è fatta di pezzi corti che si incastrano e si bloccano con perni stampati. Le uniche viti sono 4 bulloni M8 sui due manicotti di traino.

Apri **Telaio_retino_montaggio.html** nel browser per vedere il modello 3D e il montaggio passo per passo.

## Pezzi da stampare

| File STL | Quantità | Dimensioni (mm) | Orientamento di stampa |
|---|---|---|---|
| nodo_angolo | 8 | 70 × 70 × 70 | appoggiato sulla faccia del cubo opposta al braccio verticale; senza supporti |
| trave_larghezza (W) | 8 | 200 × 34 × 34 | sdraiata, lettera incisa verso l'alto |
| trave_lunghezza (L) | 8 | 125 × 34 × 34 | sdraiata, lettera incisa verso l'alto |
| trave_altezza (H) | 4 | 165 × 34 × 34 | sdraiata, lettera incisa verso l'alto |
| manicotto | 6 | 70 × 40 × 40 | in piedi |
| manicotto_traino | 2 | 70 × 84 × 40 | in piedi, supporti solo sotto l'occhiello |
| perno | 40 (+6 di scorta) | Ø 7,8 × 51 | sdraiato sul lato piatto (più resistente) |
| staffa_galleggiante | 4 | 113 × 25 × 76 | sdraiata sul fianco |
| provino_sede + provino_tenone | 1 + 1 | – | da stampare per primi |

Il pezzo più lungo misura 200 mm: entra in una stampante con piano da 220 × 220 mm. Quattro perni sono sostituiti dai bulloni M8, quindi ne servono 36; 40 lascia un po' di scorta.

## Impostazioni consigliate

- Materiale: **PETG** (o ASA). Il PLA all'aperto e in acqua si deforma.
- Ugello 0,4 mm, strato 0,2–0,28 mm, **4 perimetri**, 5 strati sopra e sotto.
- Riempimento gyroid 30–40 % per nodi e manicotti, 25 % per le travi, 100 % per i perni.
- Filamento totale stimato 3–3,5 kg (circa 4 bobine da 1 kg).

## Prima di stampare tutto: provino di tolleranza

Stampa **provino_sede** e **provino_tenone** con lo stesso materiale e le stesse impostazioni. Il tenone deve entrare a mano nella sede, senza gioco evidente, e il perno deve passare nei due fori allineati.

- Troppo stretto: carteggia, oppure in `sorgente/model.py` riduci `T` (tenone, ora 29,4 mm) di 0,1–0,2 mm e rigenera.
- Troppo largo: aumenta `T` di 0,1–0,2 mm.

## Ferramenta e materiali

- 4 bulloni M8 × 50 con dado autobloccante e rondelle (manicotti di traino).
- Circa 40 fascette da 3,6 mm, una nel foro in fondo a ogni perno, per non farlo sfilare.
- Fascette per fissare il bordo della rete attorno al rettangolo anteriore (la bocca).
- 2 tubi galleggianti Ø 60 mm lunghi circa 30 cm (es. polietilene espanso).
- Cima e anello per la briglia di traino.

## Ordine di montaggio (dettagli nella pagina HTML)

1. Base della bocca: 2 nodi + 2 travi W + manicotto di traino.
2. Montanti anteriori: 2 travi H.
3. Chiusura della bocca: 2 nodi + 2 travi W + manicotto di traino; perni orizzontali nei montanti.
4. Rettangolo posteriore, uguale ma con manicotti normali.
5. Collegamento con 8 travi L e 4 manicotti.
6. Staffe a scatto e galleggianti sulle travi longitudinali superiori.
7. Rete fissata con fascette alla bocca; bicchiere di raccolta in fondo.
8. Briglia a due punti dagli occhielli di traino.

## Cose da verificare nelle prove

- Rigidità del telaio montato: se si torce, si possono aggiungere diagonali o pannelli laterali.
- Tenuta dei perni stampati sotto traino: in caso di rottura si sostituiscono con bulloni M8.
- Galleggiamento: il PETG è più denso dell'acqua, quindi i galleggianti servono. Controlla che la bocca resti a pelo d'acqua.

## Cambiare le misure (quando sapremo com'è fatta la rete)

Serve Python con CadQuery (`pip install cadquery`). Dalla cartella `sorgente`:

```
python genera_telaio.py --diametro 40          # bocca della rete tonda da 40 cm
python genera_telaio.py --circonferenza 126    # oppure la circonferenza misurata, in cm
python genera_telaio.py --larghezza 55 --altezza 24 --lunghezza 30
python genera_telaio.py --diametro 40 --solo-calcolo   # mostra solo le misure
```

Opzioni utili: `--piano 256` (lato del piano della stampante, in mm) e `--tolleranza 29.2` (lato del tenone: più piccolo = incastro più lasco).

Lo script ricalcola le travi, controlla che i pezzi entrino nella stampante, stima il filamento e salva STL e STEP nella cartella `output`. La rete si fissa attorno alle travi della bocca: lo script fa coincidere quel perimetro con la circonferenza della rete.

## Cartelle

- `STL/`: file per lo slicer.
- `STEP/`: singoli pezzi e `TELAIO_ASSEMBLATO.step`, apribili in Fusion, FreeCAD o SolidWorks.
- `sorgente/`: script CadQuery parametrici. Cambiando le misure in cima a `model.py` si rigenerano tutti i pezzi.
