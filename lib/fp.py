"""Calculs de Factory Physics et d'évaluation de performance (sans interface).

Notations (Hopp & Spearman, *Factory Physics*) :
  TH  débit (throughput), WIP en-cours, CT temps de cycle (temps de séjour),
  t_e temps opératoire effectif moyen, c_e² SCV (carré du coefficient de variation) du temps opératoire,
  c_a² SCV des inter-arrivées, u taux d'utilisation, m nombre de machines identiques au poste.
"""
from __future__ import annotations

import math

import numpy as np


# ───────────────────────────── Loi de Little et cas de référence ─────────────────────────────

def little(wip=None, th=None, ct=None):
    """Complète le triplet WIP = TH × CT à partir de deux valeurs connues."""
    if wip is None:
        return th * ct, th, ct
    if th is None:
        return wip, wip / ct, ct
    return wip, th, wip / th


def ligne_reference(rb: float, t0: float, w):
    """Meilleur cas, pire cas et pire cas pratique (PWC) pour un WIP w (scalaire ou tableau).

    Renvoie un dict de tableaux : TH et CT pour chaque cas, et W0 = rb·T0 (WIP critique).
    """
    w = np.asarray(w, dtype=float)
    w0 = rb * t0
    best_th = np.where(w <= w0, w / t0, rb)
    best_ct = np.where(w <= w0, t0, w / rb)
    worst_th = np.full_like(w, 1.0 / t0)
    worst_ct = w * t0
    pwc_th = w / (w0 + w - 1.0) * rb
    pwc_ct = t0 + (w - 1.0) / rb
    return dict(W0=w0, best_th=best_th, best_ct=best_ct, worst_th=worst_th, worst_ct=worst_ct,
                pwc_th=pwc_th, pwc_ct=pwc_ct)


def zone_ligne(th_obs: float, w: float, rb: float, t0: float) -> str:
    """Situe un point (WIP, TH) observé par rapport au PWC : « bonne » ou « mauvaise » zone."""
    ref = ligne_reference(rb, t0, [w])
    pwc, best = float(ref["pwc_th"][0]), float(ref["best_th"][0])
    if th_obs > best * 1.0001:
        return "impossible"
    return "bonne" if th_obs >= pwc else "mauvaise"


# ───────────────────────────── Files d'attente élémentaires ─────────────────────────────

def erlang_c(c: int, a: float) -> float:
    """Probabilité d'attendre dans une M/M/c (a = λ/μ, charge offerte, a < c)."""
    if a >= c:
        return 1.0
    s, term = 1.0, 1.0
    for k in range(1, c):
        term *= a / k
        s += term
    term *= a / c          # a^c / c!
    last = term * c / (c - a)
    return last / (s + last)


def mmc(lam: float, mu: float, c: int = 1) -> dict:
    """Indicateurs d'une file M/M/c en régime permanent (temps dans l'unité de 1/λ)."""
    a = lam / mu
    rho = a / c
    if rho >= 1:
        return dict(stable=False, rho=rho)
    pw = erlang_c(c, a)
    wq = pw / (c * mu - lam)
    w = wq + 1 / mu
    # P0
    s = sum(a ** k / math.factorial(k) for k in range(c))
    p0 = 1.0 / (s + a ** c / math.factorial(c) / (1 - rho))
    return dict(stable=True, rho=rho, Pattente=pw, P0=p0, Wq=wq, W=w, Lq=lam * wq, L=lam * w)


def mmc_pn(lam: float, mu: float, c: int, nmax: int) -> np.ndarray:
    """Distribution du nombre de clients P(N = n), n = 0..nmax, pour une M/M/c stable."""
    r = mmc(lam, mu, c)
    a, rho, p0 = lam / mu, r["rho"], r["P0"]
    p = []
    for n in range(nmax + 1):
        if n < c:
            p.append(p0 * a ** n / math.factorial(n))
        else:
            p.append(p0 * a ** c / math.factorial(c) * rho ** (n - c))
    return np.array(p)


def mm1k(lam: float, mu: float, k: int) -> dict:
    """File M/M/1/K (capacité K clients, service compris) : clients refusés quand le système est plein."""
    a = lam / mu
    n = np.arange(k + 1)
    if abs(a - 1) < 1e-12:
        p = np.full(k + 1, 1.0 / (k + 1))
    else:
        p = (1 - a) * a ** n / (1 - a ** (k + 1))
    L = float((n * p).sum())
    lam_eff = lam * (1 - p[k])
    W = L / lam_eff if lam_eff > 0 else float("nan")
    Lq = L - (1 - p[0])
    return dict(stable=True, rho=lam_eff / mu, P0=float(p[0]), Pbloc=float(p[k]), lam_eff=lam_eff,
                L=L, W=W, Lq=Lq, Wq=Lq / lam_eff if lam_eff > 0 else float("nan"), pn=p)


def ggc(lam: float, te: float, ca2: float, ce2: float, m: int = 1) -> dict:
    """Approximation G/G/m : Kingman (m = 1) généralisée par Sakasegawa (« équation VUT »).

    CTq = V · U · T  avec  V = (c_a² + c_e²)/2,  U = u^(√(2(m+1)) − 1) / (m(1 − u)),  T = t_e.
    """
    u = lam * te / m
    if u >= 1:
        return dict(stable=False, rho=u)
    V = (ca2 + ce2) / 2
    U = u ** (math.sqrt(2 * (m + 1)) - 1) / (m * (1 - u))
    wq = V * U * te
    w = wq + te
    return dict(stable=True, rho=u, V=V, U=U, T=te, Wq=wq, W=w, Lq=lam * wq, L=lam * w)


def cd2_sortie(u: float, ca2: float, ce2: float, m: int = 1) -> float:
    """SCV des départs d'un poste (lien de flux, Hopp & Spearman) : variabilité transmise au poste suivant."""
    return 1 + (1 - u ** 2) * (ca2 - 1) + u ** 2 / math.sqrt(m) * (ce2 - 1)


# ───────────────────────────── Ligne de production en série ─────────────────────────────

def ligne_serie(stations: list[dict], lam: float, ca2: float) -> dict:
    """Ligne en série alimentée au débit λ : utilisation, goulot et temps de cycle par la VUT.

    stations : liste de dict(nom, m, te, ce2). Les temps sont dans une même unité ; λ en pièces par unité.
    """
    rows, ca2_in, total_ct, total_wip = [], ca2, 0.0, 0.0
    capa = [s["m"] / s["te"] for s in stations]
    rb = min(capa)
    t0 = sum(s["te"] for s in stations)
    for s, cap in zip(stations, capa):
        r = ggc(lam, s["te"], ca2_in, s["ce2"], s["m"])
        u = lam * s["te"] / s["m"]
        row = dict(Poste=s["nom"], m=s["m"], te=s["te"], ce2=s["ce2"], ca2=ca2_in, Capacité=cap, u=u,
                   CTq=r.get("Wq", float("inf")), CT=r.get("W", float("inf")), WIP=r.get("L", float("inf")))
        rows.append(row)
        if r["stable"]:
            total_ct += r["W"]
            total_wip += r["L"]
            ca2_in = cd2_sortie(u, ca2_in, s["ce2"], s["m"])
        else:
            total_ct = total_wip = float("inf")
            ca2_in = float("nan")
    gidx = int(np.argmin(capa))
    return dict(rows=rows, rb=rb, T0=t0, W0=rb * t0, goulot=stations[gidx]["nom"], igoulot=gidx,
                CT=total_ct, WIP=total_wip, stable=lam < rb)


# ───────────────────────────── Réseau de Jackson ouvert ─────────────────────────────

def jackson(gamma, P, mu, c) -> dict:
    """Réseau de Jackson ouvert : λ = γ + Pᵀ λ, puis chaque poste traité comme une M/M/c.

    gamma : arrivées externes par poste ; P[i][j] : probabilité d'aller de i vers j après service ;
    mu : taux de service d'un serveur ; c : nombre de serveurs.
    """
    gamma, P, mu = np.asarray(gamma, float), np.asarray(P, float), np.asarray(mu, float)
    n = len(gamma)
    A = np.eye(n) - P.T
    lam = np.linalg.solve(A, gamma)
    stations = [mmc(lam[i], mu[i], int(c[i])) for i in range(n)]
    stable = all(s["stable"] for s in stations)
    L = sum(s["L"] for s in stations) if stable else float("inf")
    g = gamma.sum()
    sortie = 1 - P.sum(axis=1)
    return dict(lam=lam, stations=stations, stable=stable, L=L, W=L / g if g > 0 else float("nan"),
                visites=lam / g if g > 0 else lam * np.nan, sortie=sortie)


# ───────────────────────────── Chaînes de Markov ─────────────────────────────

def regime_permanent_discret(P) -> np.ndarray:
    """π tel que π P = π, Σπ = 1 (chaîne à temps discret irréductible)."""
    P = np.asarray(P, float)
    n = len(P)
    A = np.vstack([P.T - np.eye(n), np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1
    pi, *_ = np.linalg.lstsq(A, b, rcond=None)
    return pi


def regime_permanent_continu(Q) -> np.ndarray:
    """π tel que π Q = 0, Σπ = 1 (chaîne à temps continu, Q = générateur)."""
    Q = np.asarray(Q, float)
    n = len(Q)
    A = np.vstack([Q.T, np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1
    pi, *_ = np.linalg.lstsq(A, b, rcond=None)
    return pi


def generateur(taux) -> np.ndarray:
    """Construit Q à partir d'une matrice de taux de transition (diagonale ignorée)."""
    Q = np.array(taux, float)
    np.fill_diagonal(Q, 0.0)
    np.fill_diagonal(Q, -Q.sum(axis=1))
    return Q


def evolution_discrete(P, p0, n: int) -> np.ndarray:
    P = np.asarray(P, float)
    out = [np.asarray(p0, float)]
    for _ in range(n):
        out.append(out[-1] @ P)
    return np.array(out)


def evolution_continue(Q, p0, t_max: float, k: int = 200):
    from scipy.linalg import expm
    Q = np.asarray(Q, float)
    ts = np.linspace(0, t_max, k)
    return ts, np.array([np.asarray(p0, float) @ expm(Q * t) for t in ts])


def temps_premier_passage(P, cible: int, continu: bool = False) -> np.ndarray:
    """Temps moyen (en pas ou en unités de temps) pour atteindre l'état `cible` depuis chaque état."""
    M = np.asarray(P, float)
    n = len(M)
    autres = [i for i in range(n) if i != cible]
    if continu:
        Qs = M[np.ix_(autres, autres)]
        m = np.linalg.solve(-Qs, np.ones(len(autres)))
    else:
        Ps = M[np.ix_(autres, autres)]
        m = np.linalg.solve(np.eye(len(autres)) - Ps, np.ones(len(autres)))
    res = np.zeros(n)
    res[autres] = m
    return res


def est_stochastique(P, tol=1e-6) -> bool:
    P = np.asarray(P, float)
    return bool((P >= -tol).all() and np.allclose(P.sum(axis=1), 1, atol=tol))


# ───────────────────────────── Simulation d'une ligne en série ─────────────────────────────

def tirages(rng, loi: str, moy: float, cv: float, n: int) -> np.ndarray:
    """Temps aléatoires positifs de moyenne `moy` et coefficient de variation `cv`."""
    if moy <= 0:
        return np.zeros(n)
    if loi == "Constante" or cv == 0:
        return np.full(n, moy)
    if loi == "Exponentielle":
        return rng.exponential(moy, n)
    if loi == "Normale tronquée":
        x = rng.normal(moy, cv * moy, n)
        return np.clip(x, 0.0, None)
    if loi == "Gamma":
        k = 1 / cv ** 2
        return rng.gamma(k, moy / k, n)
    # Log-normale
    s2 = math.log(1 + cv ** 2)
    return rng.lognormal(math.log(moy) - s2 / 2, math.sqrt(s2), n)


def simuler_ligne(stations: list[dict], n_pieces: int, arrivee: dict, graine: int = 1,
                  echauffement: float = 0.1) -> dict:
    """Simulation d'une ligne en série, une machine par poste, stocks intermédiaires finis
    (blocage après service, BAS) par la récurrence sur les dates de départ.

    stations : dict(nom, loi, te, cv, B) — B = taille du stock en amont du poste (inf possible ; ignoré au 1er).
    arrivee  : dict(mode="saturé") ou dict(mode="aléatoire", loi, ta, cv).
    """
    rng = np.random.default_rng(graine)
    J, N = len(stations), n_pieces
    S = np.array([tirages(rng, s["loi"], s["te"], s["cv"], N) for s in stations])     # J × N
    if arrivee["mode"] == "saturé":
        A = np.zeros(N)
    else:
        A = np.cumsum(tirages(rng, arrivee["loi"], arrivee["ta"], arrivee["cv"], N))
    B = [math.inf] + [s.get("B", math.inf) for s in stations[1:]]
    debut = np.zeros((J, N))
    fin = np.zeros((J, N))
    D = np.zeros((J, N))          # date où la pièce quitte le poste j (libère la machine)
    for i in range(N):
        for j in range(J):
            pret = A[i] if j == 0 else D[j - 1, i]
            libre = D[j, i - 1] if i > 0 else 0.0
            debut[j, i] = max(pret, libre)
            fin[j, i] = debut[j, i] + S[j, i]
            D[j, i] = fin[j, i]
            if j < J - 1 and B[j + 1] != math.inf:
                # blocage après service : il faut une place dans (stock B + machine) du poste suivant,
                # donc que la pièce i − B − 1 ait quitté le poste j+1
                k = i - int(B[j + 1]) - 1
                if k >= 0:
                    D[j, i] = max(D[j, i], D[j + 1, k])
    entree = A if arrivee["mode"] != "saturé" else debut[0]
    sortie = D[-1]
    i0 = int(N * echauffement)
    duree = sortie[-1] - sortie[i0]
    th = (N - 1 - i0) / duree if duree > 0 else float("nan")
    ct = float(np.mean(sortie[i0:] - entree[i0:]))
    occup = S[:, i0:].sum(axis=1) / (sortie[-1] - debut[0, i0]) if sortie[-1] > debut[0, i0] else S[:, 0] * np.nan
    bloque = (D[:-1, i0:] - fin[:-1, i0:]).sum(axis=1) / (sortie[-1] - debut[0, i0])
    attente = debut[:, i0:] - np.vstack([entree[i0:], D[:-1, i0:]])
    return dict(TH=th, CT=ct, WIP=th * ct, utilisation=occup, blocage=np.append(bloque, 0.0),
                attente=attente.mean(axis=1), entree=entree, sortie=sortie, i0=i0)


def wip_dans_le_temps(entree, sortie, k: int = 400):
    """Nombre de pièces dans la ligne au cours du temps (courbe en escalier échantillonnée)."""
    t = np.linspace(0, sortie[-1], k)
    w = np.searchsorted(np.sort(entree), t, side="right") - np.searchsorted(np.sort(sortie), t, side="right")
    return t, w
