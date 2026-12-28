# Tombola napoletana

App per giocare a tombola dal telefono o dal computer, in una pagina web senza installazione.

- Da 1 a 6 cartelle insieme, con colori diversi e finestrelle che si chiudono sui numeri usciti.
- Tabellone da 1 a 90, con i nomi della smorfia.
- Avviso per ambo, terno, quaterna, cinquina, tombola e tombolino. I premi che non si fanno si spengono nelle impostazioni.
- Copia delle cartelle vere da una foto: i numeri li legge il dispositivo e la foto non viene inviata a nessuno.
- Ascolto dei numeri chiamati con il microfono, nei browser che lo permettono. Il riconoscimento vocale è quello del browser, che può inviare l'audio al proprio servizio.

## Uso

Servono `index.html` e `lettore.js` nella stessa cartella. Per provarla in locale:

    python3 -m http.server

e poi apri `http://localhost:8000`. Il microfono funziona solo su `localhost` o in HTTPS.

La partita resta salvata nel browser che usi.

## Lettore di foto

`lettore.js` contiene una piccola rete neurale, addestrata solo su cartelle disegnate dal programma, e le regole della cartella (5 numeri per riga, una decina per colonna, nessun doppione). È generato: per cambiarlo modifica `addestramento/lettore.src.js`.

Per rifare l'addestramento servono Python e `pip install jax numpy opencv-python-headless pillow`:

    cd addestramento
    python3 scarica_font.py
    for i in 1 2 3 4; do python3 genera.py $i 5500; done
    python3 addestra.py 5
    python3 esporta.py
