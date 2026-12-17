"""ResiliScope : application web de prédiction du risque de résiliation d'un abonné télécom."""
import altair as alt
import pandas as pd
import streamlit as st

from modele import LIMITES, ErreurModele, charger_artefact, facteurs_influents, predire

st.set_page_config(page_title="ResiliScope · Risque de résiliation", page_icon="📡",
                   layout="wide", initial_sidebar_state="expanded")

VIOLET, BLEU, CYAN, ROSE, AMBRE, VERT = "#7C3AED", "#3B82F6", "#22D3EE", "#F472B6", "#FBBF24", "#34D399"
TEXTE, DOUX = "#E6EAF5", "#94A3B8"

# ============================================================== STYLE (thème sombre futuriste)
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;500;600&display=swap');
:root{--panel:rgba(255,255,255,.045);--bord:rgba(255,255,255,.10);--violet:#7C3AED;--bleu:#3B82F6;
      --cyan:#22D3EE;--rose:#F472B6;--txt:#E6EAF5;--doux:#94A3B8;}
html, body, .stApp, [class*="css"]{font-family:'Inter',system-ui,sans-serif;}
.stApp{background:
   radial-gradient(1000px 520px at 6% -8%, rgba(124,58,237,.34), transparent 60%),
   radial-gradient(900px 520px at 100% 0%, rgba(34,211,238,.18), transparent 60%),
   radial-gradient(800px 600px at 50% 125%, rgba(244,114,182,.12), transparent 60%), #070B1A;
   color:var(--txt);}
h1,h2,h3,h4{font-family:'Space Grotesk','Inter',sans-serif;letter-spacing:-.02em;color:var(--txt);}
header[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"]{visibility:hidden;}
.block-container{padding-top:2.2rem;max-width:1180px;}

section[data-testid="stSidebar"]{background:rgba(9,13,30,.78);backdrop-filter:blur(14px);border-right:1px solid var(--bord);}
.marque{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:1.45rem;
        background:linear-gradient(90deg,var(--violet),var(--cyan));-webkit-background-clip:text;
        background-clip:text;-webkit-text-fill-color:transparent;}
.marque-sous{color:var(--doux);font-size:.8rem;margin-bottom:1rem;}
.etat{display:inline-flex;align-items:center;gap:.45rem;font-size:.78rem;color:var(--doux);
      border:1px solid var(--bord);border-radius:999px;padding:.25rem .7rem;margin-top:.6rem;}
.point{width:8px;height:8px;border-radius:50%;background:#34D399;box-shadow:0 0 10px #34D399;animation:pouls 2s infinite;}

@keyframes monter{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes pouls{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes flotter{0%,100%{transform:translateY(0)}50%{transform:translateY(-18px)}}
@keyframes remplir{from{stroke-dashoffset:251.33}to{stroke-dashoffset:var(--cible)}}
.reveal{animation:monter .7s ease both;}

.hero{position:relative;overflow:hidden;border:1px solid var(--bord);border-radius:26px;
      padding:3rem 2.4rem 2.6rem;margin-bottom:1.4rem;
      background:linear-gradient(135deg,rgba(124,58,237,.18),rgba(59,130,246,.08) 55%,rgba(34,211,238,.12));
      backdrop-filter:blur(8px);}
.orb{position:absolute;border-radius:50%;filter:blur(46px);opacity:.55;animation:flotter 9s ease-in-out infinite;}
.o1{width:220px;height:220px;background:var(--violet);top:-70px;right:8%;}
.o2{width:180px;height:180px;background:var(--cyan);bottom:-80px;right:30%;animation-delay:-4s;}
.badge{display:inline-block;font-size:.75rem;letter-spacing:.08em;text-transform:uppercase;color:var(--cyan);
       border:1px solid rgba(34,211,238,.4);background:rgba(34,211,238,.08);border-radius:999px;padding:.3rem .8rem;}
.hero-titre{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:3rem;line-height:1.08;margin:1rem 0 .8rem;position:relative;}
.degrade{background:linear-gradient(90deg,#A78BFA,#60A5FA 45%,#22D3EE);-webkit-background-clip:text;
         background-clip:text;-webkit-text-fill-color:transparent;}
.hero-sous{color:var(--doux);font-size:1.08rem;max-width:620px;position:relative;}

.glass{background:var(--panel);border:1px solid var(--bord);border-radius:18px;padding:1.15rem 1.3rem;
       backdrop-filter:blur(10px);height:100%;transition:.3s;}
.glass:hover{border-color:rgba(34,211,238,.45);box-shadow:0 0 28px rgba(34,211,238,.12);transform:translateY(-2px);}
.glass h4{margin:.1rem 0 .35rem;font-size:1.05rem;}
.glass p, .glass li{color:var(--doux);font-size:.93rem;margin:0;}
.icone{font-size:1.6rem;margin-bottom:.3rem;}

.kpi{background:var(--panel);border:1px solid var(--bord);border-radius:18px;padding:1rem 1.2rem;
     position:relative;overflow:hidden;height:100%;}
.kpi::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--accent,#22D3EE);
             box-shadow:0 0 16px var(--accent,#22D3EE);}
.kpi-t{color:var(--doux);font-size:.82rem;text-transform:uppercase;letter-spacing:.06em;}
.kpi-v{font-family:'Space Grotesk',sans-serif;font-size:2rem;font-weight:700;line-height:1.2;color:var(--txt);}
.kpi-n{color:var(--doux);font-size:.8rem;}

.titre-section{font-family:'Space Grotesk',sans-serif;font-size:1.25rem;font-weight:700;margin:1.6rem 0 .7rem;}
.etape{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:1.6rem;
       background:linear-gradient(90deg,var(--violet),var(--cyan));-webkit-background-clip:text;
       background-clip:text;-webkit-text-fill-color:transparent;}

.jauge-boite{display:flex;flex-direction:column;align-items:center;padding:1rem 1rem 1.2rem;}
.jauge{width:100%;max-width:340px;overflow:visible;}
.arc{animation:remplir 1.4s cubic-bezier(.2,.8,.2,1) both;filter:drop-shadow(0 0 7px var(--couleur));}
.niveau{font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:1.35rem;margin-top:.2rem;}
.sous-niveau{color:var(--doux);font-size:.92rem;text-align:center;max-width:360px;}

.puce{display:flex;justify-content:space-between;align-items:center;gap:.6rem;border:1px solid var(--bord);
      border-radius:12px;padding:.55rem .85rem;margin-bottom:.5rem;background:var(--panel);font-size:.92rem;}
.puce b{font-weight:600;color:var(--txt);} .puce span{color:var(--doux);}
.hausse{color:#F472B6;font-weight:600;} .baisse{color:#34D399;font-weight:600;}
.conseil{border:1px solid rgba(34,211,238,.35);background:linear-gradient(135deg,rgba(34,211,238,.10),rgba(124,58,237,.10));
         border-radius:16px;padding:1rem 1.2rem;margin-top:.8rem;}
.conseil b{color:var(--cyan);}
.mention{color:var(--doux);font-size:.82rem;margin-top:.6rem;}

[data-testid="stForm"]{background:var(--panel);border:1px solid var(--bord);border-radius:20px;
                       padding:1.3rem 1.5rem;backdrop-filter:blur(10px);}
.stButton>button, [data-testid="stFormSubmitButton"]>button{border-radius:12px;border:1px solid var(--bord);
    background:var(--panel);color:var(--txt);transition:.25s;font-weight:500;}
.stButton>button:hover, [data-testid="stFormSubmitButton"]>button:hover{border-color:var(--cyan);color:#fff;
    box-shadow:0 0 18px rgba(34,211,238,.35);transform:translateY(-1px);}
button[kind="primary"], button[kind="primaryFormSubmit"],
[data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]{
    background:linear-gradient(135deg,var(--violet),var(--bleu) 60%,var(--cyan))!important;border:none!important;
    color:#fff!important;font-weight:600!important;padding:.55rem 1.6rem!important;}
[data-baseweb="tab-highlight"]{background:linear-gradient(90deg,var(--violet),var(--cyan))!important;height:3px!important;}
[data-baseweb="tab"]{font-weight:500;}

@media (max-width:640px){
  .hero{padding:2rem 1.2rem;} .hero-titre{font-size:2rem;} .kpi-v{font-size:1.5rem;}
}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ============================================================== OUTILS D'AFFICHAGE
def html(texte: str) -> str:
    """Met le HTML sur une ligne (évite que Markdown le prenne pour du code)."""
    return " ".join(ligne.strip() for ligne in texte.strip().splitlines())


def afficher(texte: str):
    st.markdown(html(texte), unsafe_allow_html=True)


def kpi(titre: str, valeur: str, note: str = "", accent: str = CYAN) -> str:
    return html(f"<div class='kpi reveal' style='--accent:{accent}'><div class='kpi-t'>{titre}</div>"
                f"<div class='kpi-v'>{valeur}</div><div class='kpi-n'>{note}</div></div>")


def carte(icone: str, titre: str, texte: str) -> str:
    return html(f"<div class='glass reveal'><div class='icone'>{icone}</div><h4>{titre}</h4><p>{texte}</p></div>")


def titre_section(texte: str):
    afficher(f"<div class='titre-section'>{texte}</div>")


NOMS = {"prepaye": "Prépayé", "postpaye": "Postpayé"}


def nom_affiche(cle) -> str:
    cle = str(cle)
    return NOMS.get(cle, cle.capitalize())


def style_graphique(chart: alt.Chart, hauteur: int = 280):
    return (chart.properties(width="container", height=hauteur)
            .configure(background="transparent")
            .configure_view(strokeWidth=0)
            .configure_axis(labelColor=DOUX, titleColor=DOUX, gridColor="rgba(255,255,255,0.07)",
                            domainColor="rgba(255,255,255,0.18)", tickColor="rgba(255,255,255,0.18)",
                            labelFontSize=12, titleFontSize=12)
            .configure_legend(labelColor=DOUX, titleColor=DOUX))


def degrade(c1: str, c2: str, vertical: bool = True):
    return alt.Gradient(gradient="linear",
                        stops=[alt.GradientStop(color=c1, offset=0), alt.GradientStop(color=c2, offset=1)],
                        x1=0 if vertical else 0, x2=0 if vertical else 1,
                        y1=1 if vertical else 0, y2=0)


def tableau_taux(donnees: dict, nom: str) -> pd.DataFrame:
    return pd.DataFrame([{nom: nom_affiche(k), "Taux de résiliation (%)": v["taux"], "Clients": v["n"]}
                         for k, v in donnees.items()])


def barres(df: pd.DataFrame, nom: str, horizontal: bool = False, trier: bool = False, hauteur: int = 280):
    taux = "Taux de résiliation (%)"
    if horizontal:
        chart = alt.Chart(df).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6,
                                       color=degrade(VIOLET, ROSE, vertical=False)).encode(
            x=alt.X(taux, title=taux), y=alt.Y(nom, sort="-x" if trier else None, title=None),
            tooltip=[nom, taux, "Clients"])
    else:
        chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6,
                                       color=degrade(VIOLET, ROSE)).encode(
            x=alt.X(nom, sort=None, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y(taux, title=taux), tooltip=[nom, taux, "Clients"])
    return style_graphique(chart, hauteur)


def tracer(chart):
    st.altair_chart(chart, theme=None)


def jauge(proba: float, couleur: str) -> str:
    """Jauge semi-circulaire animée (SVG)."""
    longueur = 251.33  # longueur de l'arc (pi * 80)
    cible = longueur * (1 - min(max(proba, 0), 100) / 100)
    return html(f"""
    <svg class="jauge" viewBox="0 0 200 118" xmlns="http://www.w3.org/2000/svg">
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="rgba(255,255,255,0.10)" stroke-width="14" stroke-linecap="round"/>
      <path class="arc" d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="{couleur}" stroke-width="14"
            stroke-linecap="round" stroke-dasharray="{longueur}" stroke-dashoffset="{cible:.2f}"
            style="--cible:{cible:.2f};--couleur:{couleur}"/>
      <text x="100" y="88" text-anchor="middle" font-size="38" font-weight="700" fill="#E6EAF5"
            font-family="Space Grotesk, Inter, sans-serif">{proba:.0f}%</text>
      <text x="100" y="108" text-anchor="middle" font-size="10" fill="#94A3B8" letter-spacing="2">PROBABILITÉ ESTIMÉE</text>
    </svg>""")


# ============================================================== CHARGEMENT DU MODÈLE
try:
    ARTEFACT = charger_artefact()
except ErreurModele as erreur:
    st.error(f"❌ {erreur}")
    st.stop()

STATS = ARTEFACT["stats"]
MET = STATS["metriques"]
TAUX_MOYEN = STATS["taux_resiliation"]
TYP = ARTEFACT["valeurs_typiques"]

LIBELLES = {
    "age": "Âge", "appels_min": "Minutes d'appel", "data_mo": "Internet (Mo)", "sms": "SMS",
    "depense_fcfa": "Dépense (FCFA)", "nb_recharges": "Nombre de recharges",
    "mobile_money": "Mobile Money", "reclamations_3m": "Réclamations (3 mois)",
    "note_reseau": "Note du réseau", "variation_conso_pct": "Variation de consommation",
    "anciennete_mois": "Ancienneté (mois)",
}


def libelle(colonne: str) -> str:
    if colonne in LIBELLES:
        return LIBELLES[colonne]
    for prefixe, nom in (("departement_", "Département"), ("zone_", "Zone"), ("type_offre_", "Offre")):
        if colonne.startswith(prefixe):
            return f"{nom} : {nom_affiche(colonne[len(prefixe):])}"
    return colonne


def valeur_affichee(champ: str, valeur) -> str:
    if champ == "mobile_money":
        return "Oui" if str(valeur).lower() in {"oui", "1"} else "Non"
    if champ == "variation_conso_pct":
        return f"{float(valeur):+.1f} %"
    if champ == "note_reseau":
        return f"{int(float(valeur))}/5"
    return f"{float(valeur):,.0f}".replace(",", " ")


CONSEILS = {
    "reclamations_3m": "Traiter en priorité ses réclamations récentes et le recontacter pour confirmer qu'elles sont résolues.",
    "note_reseau": "Vérifier la qualité du réseau dans sa zone et lui faire un geste commercial si le service est dégradé.",
    "variation_conso_pct": "Sa consommation baisse : proposer un bonus data ou une offre adaptée à son usage avant qu'il parte.",
    "depense_fcfa": "Sa dépense diffère du profil habituel : lui proposer un forfait mieux adapté à son budget.",
    "anciennete_mois": "Client récent : renforcer l'accompagnement des premiers mois (bienvenue, bonus de fidélité).",
    "nb_recharges": "Recharges peu fréquentes : l'inciter à recharger avec une promotion ciblée.",
    "data_mo": "Usage Internet atypique : lui proposer un pack data adapté.",
    "appels_min": "Usage des appels atypique : lui proposer un forfait appels adapté.",
}


# ============================================================== NAVIGATION
PAGES = ["🏠 Accueil", "📊 Tableau de bord", "🔮 Prédiction", "🧠 Le modèle", "⚠️ Limites"]
st.session_state.setdefault("page", PAGES[0])


def aller(page: str):
    st.session_state["page"] = page


with st.sidebar:
    afficher("<div class='marque'>📡 ResiliScope</div><div class='marque-sous'>Anticiper les départs d'abonnés</div>")
    st.radio("Navigation", PAGES, key="page", label_visibility="collapsed")
    afficher(f"<div class='etat'><span class='point'></span>Modèle actif · AUC {MET['auc']}</div>")
    st.caption("Projet de Machine Learning · classification (forêt aléatoire).")


# ============================================================== PAGES
def page_accueil():
    afficher("""
    <div class="hero reveal"><div class="orb o1"></div><div class="orb o2"></div>
      <span class="badge">Intelligence artificielle · Télécom</span>
      <div class="hero-titre">Anticipez les départs,<br><span class="degrade">fidélisez vos abonnés.</span></div>
      <div class="hero-sous">ResiliScope estime en quelques secondes la probabilité qu'un abonné résilie,
      pour agir avant qu'il ne soit trop tard.</div>
    </div>""")
    st.button("Lancer une prédiction  →", type="primary", on_click=aller, args=("🔮 Prédiction",))

    st.write("")
    c1, c2, c3 = st.columns(3)
    c1.markdown(kpi("Clients analysés", f"{STATS['n_clients']:,}".replace(",", " "), "base d'entraînement", CYAN), unsafe_allow_html=True)
    c2.markdown(kpi("Taux de résiliation", f"{TAUX_MOYEN} %", "observé dans les données", ROSE), unsafe_allow_html=True)
    c3.markdown(kpi("Qualité du modèle", f"{MET['auc']}", "AUC (1 = parfait)", VIOLET), unsafe_allow_html=True)

    titre_section("Comment ça marche")
    c1, c2, c3 = st.columns(3)
    c1.markdown(carte("📝", "1 · Saisir", "Renseignez le profil de l'abonné : consommation, dépenses, réseau, réclamations..."), unsafe_allow_html=True)
    c2.markdown(carte("⚡", "2 · Analyser", "Le modèle compare ce profil à des milliers de clients passés et calcule un risque."), unsafe_allow_html=True)
    c3.markdown(carte("🎯", "3 · Agir", "Obtenez les facteurs qui pèsent le plus et une action conseillée."), unsafe_allow_html=True)
    st.write("")
    st.info("ℹ️ Le résultat est une **estimation statistique**, pas une certitude. Voir la page « Limites ».")


def page_dashboard():
    afficher("<h1 class='reveal'>📊 Tableau de bord</h1>")
    st.caption("Ce que montrent les données d'entraînement, après nettoyage.")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(kpi("Clients", f"{STATS['n_clients']:,}".replace(",", " "), "après nettoyage", CYAN), unsafe_allow_html=True)
    c2.markdown(kpi("Taux de résiliation", f"{TAUX_MOYEN} %", "dans les données", ROSE), unsafe_allow_html=True)
    c3.markdown(kpi("Bonnes réponses", f"{MET['accuracy'] * 100:.1f} %", "sur le jeu de test", VERT), unsafe_allow_html=True)
    c4.markdown(kpi("AUC", f"{MET['auc']}", "qualité du classement", VIOLET), unsafe_allow_html=True)

    def plus_risque(donnees, minimum=100):
        candidats = [(k, v) for k, v in donnees.items() if v["n"] >= minimum]
        return max(candidats, key=lambda kv: kv[1]["taux"])

    titre_section("Les profils qui résilient le plus")
    o, z, d, r = (plus_risque(STATS["par_offre"]), plus_risque(STATS["par_zone"]),
                  plus_risque(STATS["par_departement"]), plus_risque(STATS["par_reclamations"], 50))
    i1, i2, i3, i4 = st.columns(4)
    i1.markdown(carte("📱", "Offre", f"<b>{nom_affiche(o[0])}</b> : {o[1]['taux']} % de résiliation"), unsafe_allow_html=True)
    i2.markdown(carte("🌍", "Zone", f"<b>{nom_affiche(z[0])}</b> : {z[1]['taux']} %"), unsafe_allow_html=True)
    i3.markdown(carte("📍", "Département", f"<b>{nom_affiche(d[0])}</b> : {d[1]['taux']} %"), unsafe_allow_html=True)
    i4.markdown(carte("📞", "Réclamations", f"<b>{r[0]}</b> réclamation(s) : {r[1]['taux']} %"), unsafe_allow_html=True)

    st.write("")
    onglets = st.tabs(["Offre et zone", "Départements", "Réclamations et réseau", "Âge"])
    with onglets[0]:
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Par type d'offre**")
            tracer(barres(tableau_taux(STATS["par_offre"], "Offre"), "Offre"))
        with g2:
            st.markdown("**Par zone**")
            tracer(barres(tableau_taux(STATS["par_zone"], "Zone"), "Zone"))
    with onglets[1]:
        st.markdown("**Taux de résiliation par département**")
        tracer(barres(tableau_taux(STATS["par_departement"], "Département"), "Département", True, True, 380))
    with onglets[2]:
        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Selon les réclamations (3 mois)**")
            tracer(barres(tableau_taux(STATS["par_reclamations"], "Réclamations"), "Réclamations"))
        with g2:
            st.markdown("**Selon la note du réseau (1 à 5)**")
            tracer(barres(tableau_taux(STATS["par_note_reseau"], "Note"), "Note"))
        st.caption("Survole une barre pour voir le nombre de clients : avec très peu de clients, le taux est peu fiable.")
    with onglets[3]:
        st.markdown("**Selon la tranche d'âge**")
        tracer(barres(tableau_taux(STATS["par_age"], "Tranche d'âge"), "Tranche d'âge"))


# ---- profils d'exemple pour le formulaire
def construire_profils():
    deps, zones, offres = ARTEFACT["departements"], ARTEFACT["zones"], ARTEFACT["offres"]
    choisir = lambda souhait, liste: souhait if souhait in liste else liste[0]
    moyen = {
        "f_departement": choisir("littoral", deps), "f_zone": choisir("urbaine", zones),
        "f_offre": choisir("prepaye", offres), "f_age": int(TYP["age"]),
        "f_appels": float(TYP["appels_min"]), "f_data": float(TYP["data_mo"]), "f_sms": int(TYP["sms"]),
        "f_variation": float(TYP["variation_conso_pct"]), "f_depense": int(TYP["depense_fcfa"]),
        "f_recharges": int(TYP["nb_recharges"]), "f_reclam": int(TYP["reclamations_3m"]),
        "f_anciennete": int(TYP["anciennete_mois"]), "f_note": int(TYP["note_reseau"]), "f_mobile": "Non",
    }
    fidele = {**moyen, "f_departement": choisir("littoral", deps), "f_zone": choisir("urbaine", zones),
              "f_offre": choisir("postpaye", offres), "f_age": 42, "f_appels": 320.0, "f_data": 9000.0,
              "f_sms": 60, "f_variation": 8.0, "f_depense": 14000, "f_recharges": 6, "f_reclam": 0,
              "f_anciennete": 60, "f_note": 5, "f_mobile": "Oui"}
    risque = {**moyen, "f_departement": choisir("zou", deps), "f_zone": choisir("rurale", zones),
              "f_offre": choisir("prepaye", offres), "f_age": 23, "f_appels": 45.0, "f_data": 0.0,
              "f_sms": 3, "f_variation": -40.0, "f_depense": 900, "f_recharges": 1, "f_reclam": 3,
              "f_anciennete": 6, "f_note": 1, "f_mobile": "Non"}
    return {"moyen": moyen, "fidele": fidele, "risque": risque}


PROFILS = construire_profils()
for cle, valeur in PROFILS["moyen"].items():
    st.session_state.setdefault(cle, valeur)


def appliquer_profil(nom: str):
    for cle, valeur in PROFILS[nom].items():
        st.session_state[cle] = valeur
    st.session_state.pop("resultat", None)


def afficher_resultat(res: dict):
    proba = res["probabilite"] * 100
    if proba < 20:
        niveau, couleur, texte = "Risque faible", VERT, "Le profil ressemble à celui de clients qui restent."
        action = "Maintenir la relation : programme de fidélité, enquête de satisfaction."
    elif proba < 50:
        niveau, couleur, texte = "Risque modéré", AMBRE, "Quelques signes de départ : à surveiller de près."
        action = "Prendre contact : proposer un bonus data ou une recharge promotionnelle."
    else:
        niveau, couleur, texte = "Risque élevé", ROSE, "Le profil ressemble à celui de clients qui ont résilié."
        action = "Action prioritaire : appel proactif et offre personnalisée dans les jours qui viennent."

    titre_section("Résultat de l'analyse")
    g, d = st.columns([1, 1])
    with g:
        afficher(f"""<div class='glass jauge-boite reveal'>{jauge(proba, couleur)}
            <div class='niveau' style='color:{couleur}'>{niveau}</div>
            <div class='sous-niveau'>{texte}</div></div>""")
    with d:
        ecart = proba - TAUX_MOYEN
        st.markdown(kpi("Écart avec la moyenne", f"{ecart:+.1f} pts",
                        f"moyenne des clients : {TAUX_MOYEN} %", couleur), unsafe_allow_html=True)
        st.write("")
        comparaison = pd.DataFrame({"Cas": ["Cet abonné", "Moyenne"], "Probabilité (%)": [proba, TAUX_MOYEN]})
        chart = alt.Chart(comparaison).mark_bar(cornerRadiusTopRight=8, cornerRadiusBottomRight=8, size=26).encode(
            x=alt.X("Probabilité (%)", scale=alt.Scale(domain=[0, 100])),
            y=alt.Y("Cas", sort=None, title=None),
            color=alt.Color("Cas", legend=None, scale=alt.Scale(range=[couleur, "#64748B"])),
            tooltip=["Cas", "Probabilité (%)"])
        tracer(style_graphique(chart, 130))

    facteurs = res["facteurs"]
    titre_section("Ce qui pèse le plus sur ce résultat")
    a, b = st.columns(2)
    with a:
        st.markdown("**⬆️ Augmentent le risque**")
        if facteurs["augmentent"]:
            for f in facteurs["augmentent"]:
                afficher(f"<div class='puce'><span><b>{LIBELLES[f['champ']]}</b> · {valeur_affichee(f['champ'], f['valeur'])}</span>"
                         f"<span class='hausse'>+{f['ecart']:.1f} pts</span></div>")
        else:
            st.caption("Aucun facteur ne se détache nettement.")
    with b:
        st.markdown("**⬇️ Réduisent le risque**")
        if facteurs["reduisent"]:
            for f in facteurs["reduisent"]:
                afficher(f"<div class='puce'><span><b>{LIBELLES[f['champ']]}</b> · {valeur_affichee(f['champ'], f['valeur'])}</span>"
                         f"<span class='baisse'>{f['ecart']:.1f} pts</span></div>")
        else:
            st.caption("Aucun facteur ne se détache nettement.")

    conseil = action
    if facteurs["augmentent"] and proba >= 20:
        conseil += " " + CONSEILS.get(facteurs["augmentent"][0]["champ"], "")
    afficher(f"<div class='conseil reveal'><b>🎯 Action conseillée</b><br>{conseil}</div>")
    afficher("<div class='mention'>⚠️ Estimation produite par un modèle statistique, pas une certitude. "
             "Les « facteurs » comparent les valeurs saisies à celles d'un client typique : ils aident à comprendre le "
             "résultat mais ne prouvent pas une cause.</div>")


def page_prediction():
    afficher("<h1 class='reveal'>🔮 Prédiction pour un abonné</h1>")
    st.write("Renseigne le profil, ou charge un exemple pour tester rapidement.")

    b1, b2, b3, _ = st.columns([1, 1, 1, 1.4])
    b1.button("😊 Client fidèle", on_click=appliquer_profil, args=("fidele",))
    b2.button("😐 Client moyen", on_click=appliquer_profil, args=("moyen",))
    b3.button("😟 Client à risque", on_click=appliquer_profil, args=("risque",))

    noms_offres = NOMS
    with st.form("formulaire"):
        st.markdown("##### 👤 Profil")
        c1, c2, c3, c4 = st.columns(4)
        c1.selectbox("Département", ARTEFACT["departements"], format_func=nom_affiche, key="f_departement")
        c2.selectbox("Zone", ARTEFACT["zones"], format_func=nom_affiche, key="f_zone")
        c3.selectbox("Type d'offre", ARTEFACT["offres"], format_func=lambda o: noms_offres.get(o, o.capitalize()), key="f_offre")
        c4.number_input("Âge", min_value=15, max_value=100, step=1, key="f_age")

        st.markdown("##### 📶 Consommation")
        c1, c2, c3, c4 = st.columns(4)
        c1.number_input("Minutes d'appel", min_value=0.0, max_value=float(LIMITES["appels_min"][1]), step=10.0, key="f_appels")
        c2.number_input("Internet (Mo)", min_value=0.0, max_value=float(LIMITES["data_mo"][1]), step=100.0, key="f_data")
        c3.number_input("SMS", min_value=0, max_value=LIMITES["sms"][1], step=1, key="f_sms")
        c4.number_input("Variation de consommation (%)", min_value=-100.0, max_value=500.0, step=1.0, key="f_variation")

        st.markdown("##### 💳 Dépenses et relation client")
        c1, c2, c3, c4 = st.columns(4)
        c1.number_input("Dépense (FCFA)", min_value=0, max_value=LIMITES["depense_fcfa"][1], step=100, key="f_depense")
        c2.number_input("Nombre de recharges", min_value=0, max_value=LIMITES["nb_recharges"][1], step=1, key="f_recharges")
        c3.number_input("Réclamations (3 mois)", min_value=0, max_value=LIMITES["reclamations_3m"][1], step=1, key="f_reclam")
        c4.number_input("Ancienneté (mois)", min_value=0, max_value=LIMITES["anciennete_mois"][1], step=1, key="f_anciennete")

        c1, c2 = st.columns(2)
        c1.slider("Note du réseau donnée par le client (1 à 5)", 1, 5, key="f_note")
        c2.radio("Utilise Mobile Money ?", ["Non", "Oui"], horizontal=True, key="f_mobile")

        lancer = st.form_submit_button("⚡ Lancer l'analyse", type="primary")

    if lancer:
        s = st.session_state
        saisie = {
            "departement": s["f_departement"], "zone": s["f_zone"], "type_offre": s["f_offre"], "age": s["f_age"],
            "appels_min": s["f_appels"], "data_mo": s["f_data"], "sms": s["f_sms"],
            "variation_conso_pct": s["f_variation"], "depense_fcfa": s["f_depense"],
            "nb_recharges": s["f_recharges"], "reclamations_3m": s["f_reclam"],
            "anciennete_mois": s["f_anciennete"], "note_reseau": s["f_note"], "mobile_money": s["f_mobile"].lower(),
        }
        try:
            resultat = predire(saisie)
            resultat["facteurs"] = facteurs_influents(saisie)
            st.session_state["resultat"] = resultat
            st.toast("Analyse terminée ✅")
        except ErreurModele as erreur:
            st.session_state.pop("resultat", None)
            st.error(f"❌ {erreur}")
        except Exception as erreur:
            st.session_state.pop("resultat", None)
            st.error(f"❌ Une erreur inattendue est survenue pendant l'analyse : {erreur}")

    if st.session_state.get("resultat"):
        afficher_resultat(st.session_state["resultat"])


def page_modele():
    afficher("<h1 class='reveal'>🧠 Fonctionnement du modèle</h1>")
    st.write("Un modèle de **classification supervisée** : il apprend sur des clients dont on connaît l'issue "
             "(résilié ou non), puis estime le risque pour de nouveaux clients.")

    titre_section("De la donnée brute à la prédiction")
    c1, c2, c3, c4 = st.columns(4)
    c1.markdown(carte("🧹", "Nettoyage", "Doublons, dates, textes unifiés, valeurs impossibles retirées."), unsafe_allow_html=True)
    c2.markdown(carte("🔢", "Préparation", "Texte transformé en nombres, valeurs manquantes complétées."), unsafe_allow_html=True)
    c3.markdown(carte("🌲", "Forêt aléatoire", "De nombreux arbres de décision qui votent ensemble."), unsafe_allow_html=True)
    c4.markdown(carte("✅", "Test", "80 % des clients pour apprendre, 20 % pour vérifier."), unsafe_allow_html=True)

    titre_section("Performances sur le jeu de test")
    a, b, c, d = st.columns(4)
    a.markdown(kpi("Bonnes réponses", f"{MET['accuracy'] * 100:.1f} %", "accuracy", VERT), unsafe_allow_html=True)
    b.markdown(kpi("Précision", f"{MET['precision'] * 100:.1f} %", "quand il annonce un départ", CYAN), unsafe_allow_html=True)
    c.markdown(kpi("Rappel", f"{MET['recall'] * 100:.1f} %", "départs détectés", ROSE), unsafe_allow_html=True)
    d.markdown(kpi("AUC", f"{MET['auc']}", "1 = parfait · 0,5 = hasard", VIOLET), unsafe_allow_html=True)

    (vn, fp), (fn, vp) = MET["matrice_confusion"]
    g, dr = st.columns(2)
    with g:
        titre_section("Matrice de confusion")
        cases = pd.DataFrame({
            "Réel": ["Reste", "Reste", "Résilie", "Résilie"],
            "Prédit": ["Reste", "Résilie", "Reste", "Résilie"],
            "Clients": [vn, fp, fn, vp]})
        base = alt.Chart(cases).encode(x=alt.X("Prédit", title="Prédit par le modèle", axis=alt.Axis(labelAngle=0)),
                                       y=alt.Y("Réel", title="Réalité", sort=["Reste", "Résilie"]))
        carres = base.mark_rect(cornerRadius=8, stroke="#070B1A", strokeWidth=3).encode(
            color=alt.Color("Clients", legend=None, scale=alt.Scale(range=["#1E1B4B", VIOLET, CYAN])))
        texte = base.mark_text(fontSize=22, fontWeight="bold", color="white").encode(text="Clients")
        tracer(style_graphique(carres + texte, 280))
        st.caption(f"Sur {MET['n_test']} clients de test.")
    with dr:
        titre_section("Variables les plus importantes")
        imp = pd.DataFrame({"Variable": [libelle(k) for k in STATS["importances"]],
                            "Importance": list(STATS["importances"].values())})
        chart = alt.Chart(imp).mark_bar(cornerRadiusTopRight=6, cornerRadiusBottomRight=6,
                                        color=degrade(BLEU, CYAN, vertical=False)).encode(
            x="Importance", y=alt.Y("Variable", sort="-x", title=None), tooltip=["Variable", "Importance"])
        tracer(style_graphique(chart, 300))


def page_limites():
    afficher("<h1 class='reveal'>⚠️ Limites du système</h1>")
    st.warning("Le résultat est une **probabilité estimée**, jamais une certitude.")
    elements = [
        ("🎯", "Départs peu nombreux", f"Seuls {TAUX_MOYEN} % des clients résilient : le modèle en détecte environ "
                                       f"<b>{MET['recall'] * 100:.0f} %</b>. Un risque « faible » ne garantit pas que le client restera."),
        ("🤏", "Prudent mais fiable", f"Quand il annonce un départ, il a raison dans environ <b>{MET['precision'] * 100:.0f} %</b> des cas, "
                                       "mais il en annonce peu."),
        ("🔗", "Corrélation ≠ causalité", "Une variable importante n'explique pas à elle seule pourquoi un client part."),
        ("📉", "Données limitées", "Le modèle ne connaît que les informations du formulaire et une période donnée. "
                                   "Si le marché ou les offres changent, ses performances peuvent baisser."),
        ("🔬", "Petits groupes", "Certains profils sont rares (par exemple 5 réclamations) : leurs taux sont peu fiables."),
        ("🧑‍💼", "Décision humaine", "L'outil aide à prioriser des actions commerciales. Il ne doit jamais servir seul à pénaliser un client."),
    ]
    for i in range(0, len(elements), 3):
        cols = st.columns(3)
        for col, (ic, titre, texte) in zip(cols, elements[i:i + 3]):
            col.markdown(carte(ic, titre, texte), unsafe_allow_html=True)
        st.write("")
    st.caption("Projet d'apprentissage : ce n'est pas un outil prêt pour la production.")


ROUTES = {
    "🏠 Accueil": page_accueil, "📊 Tableau de bord": page_dashboard, "🔮 Prédiction": page_prediction,
    "🧠 Le modèle": page_modele, "⚠️ Limites": page_limites,
}
ROUTES[st.session_state["page"]]()
