import sys, time, requests
sys.argv = ["x", "http://127.0.0.1:7100", "50"]
g = {}
exec(open("client_resilient.py").read().split("def mesurer")[0], g)
from resilience import Disjoncteur, DisjoncteurOuvert
appel, URL = g["appel"], g["URL"]

def essai(seuil, delai):
    requests.post(URL + "/reglage", json={"erreur": 100, "latence": 0, "appels": 0})
    dj = Disjoncteur(seuil=seuil, delai=delai)
    t0 = time.monotonic(); revenu = None; refuses = 0
    while time.monotonic() - t0 < 20:
        t = time.monotonic() - t0
        if revenu is None and t >= 3:
            requests.post(URL + "/reglage", json={"erreur": 0, "latence": 0, "appels": 0})
            revenu = t
        try:
            dj.appeler(appel)
            if revenu is not None:
                print("seuil=%d delai=%d : reprise %.2f s après le retour du service, %d appels refusés"
                      % (seuil, delai, t - revenu, refuses)); return
        except DisjoncteurOuvert:
            refuses += 1
        except Exception:
            pass
        time.sleep(0.05)
    print("seuil=%d delai=%d : pas de reprise en 20 s" % (seuil, delai))

for s, d in [(2, 1), (5, 1), (10, 1), (2, 5), (5, 5), (10, 5)]:
    essai(s, d)
requests.post(URL + "/reglage", json={"erreur": 0, "latence": 0, "appels": 0})
