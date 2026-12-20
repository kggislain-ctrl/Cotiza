"""Messages prêts à envoyer sur WhatsApp.

Coutiza ne se « connecte » pas aux groupes WhatsApp (l'API officielle ne le permet pas pour
les groupes existants). À la place, l'application prépare un message clair et ouvre WhatsApp :
la trésorière n'a plus qu'à choisir le groupe et à envoyer.
"""
from __future__ import annotations

from urllib.parse import quote

from ..utils import normalize_phone


def whatsapp_url(texte: str, telephone: str | None = None) -> str:
    """Lien wa.me : sans numéro, WhatsApp demande à qui envoyer (groupe ou contact)."""
    numero = normalize_phone(telephone) if telephone else ""
    return f"https://wa.me/{numero}?text={quote(texte)}"


def texte_point_seance(t, tontine: dict, seance: dict, resume: dict) -> str:
    lignes = [
        f"*{tontine['nom']}*",
        t("wa_header", n=seance["numero"], date=t.date(seance["date_seance"])),
    ]
    if seance.get("beneficiaire_nom"):
        lignes.append(t("wa_receives", nom=seance["beneficiaire_nom"]))
    lignes += [
        "",
        t("wa_collected", collecte=t.money(resume["collecte"]), attendu=t.money(resume["attendu"]),
          payes=resume["nb_payes"], total=resume["nb_total"]),
        "",
    ]
    if resume["payes"]:
        lignes.append(t("wa_paid_title"))
        lignes += [f"• {r['nom']}" for r in resume["payes"]]
        lignes.append("")
    if resume["impayes"]:
        lignes.append(t("wa_unpaid_title"))
        lignes += [f"• {r['nom']} ({t.money(r['montant_du'])})" for r in resume["impayes"]]
    else:
        lignes.append(t("wa_all_paid"))
    lignes += ["", f"_{t('wa_footer')}_"]
    return "\n".join(lignes)


def texte_ordre(t, tontine: dict, ordre: list[dict]) -> str:
    lignes = [f"*{tontine['nom']}*", t("wa_order_title", n=tontine["cycle"]), ""]
    prochain_vu = False
    for r in ordre:
        if r["recu"]:
            fin = f"✅ {t('wa_order_received')}"
        else:
            fin = t.date(r["date_prevue"])
            if not prochain_vu:
                fin += f" ← {t('wa_order_next')}"
                prochain_vu = True
        lignes.append(f"{r['position']}. {r['nom']} – {fin}")
    lignes += ["", f"_{t('wa_footer')}_"]
    return "\n".join(lignes)


def texte_rappel(t, tontine: dict, seance: dict, paiement: dict) -> str:
    return t("wa_reminder", nom=paiement["nom"], tontine=tontine["nom"],
             montant=t.money(paiement["montant_du"]), date=t.date(seance["date_seance"]))
