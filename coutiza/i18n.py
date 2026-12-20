"""Textes de l'application en français et en anglais.

Règle d'or : des mots simples, ceux qu'on utilise en réunion de tontine.
Chaque bouton dit exactement ce qu'il fait.
"""
from __future__ import annotations

from datetime import date

from .utils import format_money

LANG_NAMES = {"fr": "Français", "en": "English"}

MONTHS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
           "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December"],
}
WEEKDAYS = {  # lundi = 0
    "fr": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
}


def format_date(d: date, lang: str) -> str:
    jour, mois = WEEKDAYS[lang][d.weekday()], MONTHS[lang][d.month - 1]
    if lang == "fr":
        return f"{jour} {d.day} {mois} {d.year}"
    return f"{jour}, {d.day} {mois} {d.year}"


STRINGS: dict[str, dict[str, str]] = {
    "fr": {
        # --- général
        "app_name": "Coutiza",
        "back": "Retour",
        "cancel": "Annuler",
        "save": "Enregistrer",
        "continue": "Continuer",
        # --- accueil
        "home_heading": "Mes tontines",
        "home_empty_title": "Bienvenue sur Coutiza",
        "home_empty_text": "Gardez les comptes de votre tontine simplement : qui a payé, qui reçoit, "
                           "et envoyez le point à tout le monde sur WhatsApp.",
        "home_create_first": "Créer ma première tontine",
        "home_new": "Nouvelle tontine",
        "home_language": "Langue",
        "card_line": "{montant} par main · {freq}",
        "freq_weekly": "chaque semaine",
        "freq_biweekly": "toutes les 2 semaines",
        "freq_monthly": "chaque mois",
        "membres_one": "{n} membre",
        "membres_other": "{n} membres",
        "mains_one": "{n} main",
        "mains_other": "{n} mains",
        # --- création d'une tontine
        "wiz_title": "Nouvelle tontine",
        "wiz_step": "Étape {n} sur {total}",
        "wiz_q_nom": "Comment s'appelle votre tontine ?",
        "wiz_h_nom": "Par exemple : Les Amies de Bonamoussadi",
        "wiz_f_nom": "Nom de la tontine",
        "wiz_q_montant": "Combien cotise chaque main ?",
        "wiz_h_montant": "Une main, c'est une part. Écrivez le montant que chaque main verse à chaque réunion.",
        "wiz_f_montant": "Montant en FCFA",
        "wiz_preview": "Chaque main cotise {montant}",
        "wiz_q_freq": "À quelle fréquence vous réunissez-vous ?",
        "wiz_q_date": "Quand a lieu la première réunion ?",
        "wiz_pick_date": "Changer la date",
        "wiz_create": "Créer ma tontine",
        # --- tableau de bord d'une tontine
        "t_per_main": "{montant} par main · {freq}",
        "t_cycle": "Cycle {n}",
        "t_next": "Prochaine réunion : n°{n}",
        "t_receives": "Reçoit : {nom}",
        "t_cycle_done": "Tout le monde a reçu : le cycle est terminé.",
        "act_add_members": "Ajouter les membres",
        "act_add_members_sub": "Commencez par écrire la liste des membres",
        "act_draw": "Tirer l'ordre au sort",
        "act_draw_sub": "Qui reçoit en premier, en deuxième…",
        "act_meeting": "Faire la réunion",
        "act_meeting_sub": "Noter qui a payé",
        "act_new_cycle": "Commencer un nouveau cycle",
        "act_new_cycle_sub": "Nouveau tirage au sort pour tout le monde",
        "btn_members": "Les membres",
        "btn_order": "Ordre de passage",
        "btn_order_sub": "Qui reçoit, et quand",
        "btn_history": "Historique",
        "btn_history_sub": "Les réunions passées",
        "btn_delete": "Supprimer cette tontine",
        "del_title": "Supprimer cette tontine ?",
        "del_text": "Tout sera effacé : membres, réunions et paiements. Cette action est définitive.",
        "del_yes": "Oui, supprimer",
        "cycle_title": "Commencer un nouveau cycle ?",
        "cycle_text": "L'ordre de passage sera tiré au sort à nouveau.",
        "cycle_yes": "Oui, commencer",
        # --- membres
        "mem_title": "Les membres",
        "mem_add": "Ajouter un membre",
        "mem_empty": "Aucun membre pour l'instant. Touchez « Ajouter un membre ».",
        "m_new_title": "Nouveau membre",
        "m_edit_title": "Modifier le membre",
        "m_name": "Nom",
        "m_phone": "Téléphone WhatsApp (facultatif)",
        "m_phone_hint": "Ex : 6 99 12 34 56",
        "m_mains": "Nombre de mains",
        "m_save_another": "Enregistrer et ajouter un autre",
        "m_remove": "Retirer",
        "m_remove_title": "Retirer {nom} ?",
        "m_remove_text": "Ses mains qui n'ont pas encore reçu seront retirées de l'ordre de passage.",
        "m_remove_yes": "Oui, retirer",
        # --- réunion
        "s_title": "Réunion n°{n}",
        "s_receives": "Reçoit aujourd'hui",
        "s_collected": "{collecte} collectés sur {attendu}",
        "s_count": "{payes} sur {total} ont payé",
        "s_hint": "Touchez un nom pour noter son paiement.",
        "s_paid": "Payé",
        "s_unpaid": "Pas payé",
        "s_remind": "Rappeler sur WhatsApp",
        "s_share": "Envoyer le point sur WhatsApp",
        "s_finish": "Terminer la réunion",
        "s_finish_title": "Terminer la réunion ?",
        "s_finish_all": "Tout le monde a payé. La réunion sera enregistrée dans l'historique.",
        "s_finish_unpaid_one": "1 personne n'a pas encore payé. Terminer quand même ?",
        "s_finish_unpaid_other": "{n} personnes n'ont pas encore payé. Terminer quand même ?",
        "s_finish_yes": "Oui, terminer",
        "s_done": "Réunion enregistrée",
        # --- ordre de passage
        "o_title": "Ordre de passage",
        "o_empty": "L'ordre de passage n'est pas encore tiré.",
        "o_draw": "Tirer au sort",
        "o_redraw": "Refaire le tirage au sort",
        "o_redraw_title": "Refaire le tirage ?",
        "o_redraw_text": "L'ordre actuel sera remplacé.",
        "o_redraw_yes": "Oui, refaire",
        "o_locked": "Le tirage ne peut plus être refait : certains ont déjà reçu.",
        "o_hint": "Pour changer l'ordre, utilisez Monter et Descendre.",
        "o_up": "Monter",
        "o_down": "Descendre",
        "o_received": "A reçu",
        "o_next": "Prochain",
        "o_waiting": "En attente",
        "o_share": "Envoyer l'ordre sur WhatsApp",
        # --- historique
        "h_title": "Historique",
        "h_empty": "Aucune réunion terminée pour l'instant.",
        "h_received": "{nom} a reçu {montant}",
        # --- langue
        "set_title": "Langue",
        "set_choose": "Choisissez la langue",
        "set_note": "Vos données restent sur ce téléphone.",
        "set_version": "Coutiza, version {v}",
        # --- erreurs
        "err_nom_vide": "Écrivez un nom.",
        "err_montant_invalide": "Écrivez un montant plus grand que zéro.",
        "err_mains_invalide": "Le nombre de mains doit être entre 1 et 20.",
        "err_frequence_invalide": "Choisissez une fréquence.",
        "err_aucun_membre": "Ajoutez d'abord des membres.",
        "err_tirage_impossible": "Le tirage ne peut plus être refait.",
        "err_pas_d_ordre": "Tirez d'abord l'ordre de passage.",
        "err_cycle_termine": "Le cycle est terminé.",
        "err_cycle_en_cours": "Le cycle n'est pas encore terminé.",
        "err_seance_cloturee": "Cette réunion est déjà terminée.",
        "err_deja_recu": "Cette personne a déjà reçu.",
        "err_introuvable": "Élément introuvable.",
        "err_inconnue": "Un problème est survenu. Réessayez.",
        # --- messages WhatsApp
        "wa_header": "Réunion n°{n} – {date}",
        "wa_receives": "Reçoit : {nom}",
        "wa_collected": "Collecté : {collecte} sur {attendu} ({payes}/{total})",
        "wa_paid_title": "✅ Ont payé :",
        "wa_unpaid_title": "⏳ Restent à payer :",
        "wa_all_paid": "🎉 Tout le monde a payé !",
        "wa_footer": "Envoyé avec Coutiza",
        "wa_order_title": "Ordre de passage – cycle {n}",
        "wa_order_received": "a reçu",
        "wa_order_next": "prochain",
        "wa_reminder": "Bonjour {nom}, petit rappel pour la tontine « {tontine} » : votre cotisation "
                       "de {montant} pour la réunion du {date} n'est pas encore notée. Merci !",
    },
    "en": {
        "app_name": "Coutiza",
        "back": "Back",
        "cancel": "Cancel",
        "save": "Save",
        "continue": "Continue",
        "home_heading": "My tontines",
        "home_empty_title": "Welcome to Coutiza",
        "home_empty_text": "Keep your tontine's accounts simple: who paid, who receives, "
                           "and send everyone the update on WhatsApp.",
        "home_create_first": "Create my first tontine",
        "home_new": "New tontine",
        "home_language": "Language",
        "card_line": "{montant} per hand · {freq}",
        "freq_weekly": "every week",
        "freq_biweekly": "every 2 weeks",
        "freq_monthly": "every month",
        "membres_one": "{n} member",
        "membres_other": "{n} members",
        "mains_one": "{n} hand",
        "mains_other": "{n} hands",
        "wiz_title": "New tontine",
        "wiz_step": "Step {n} of {total}",
        "wiz_q_nom": "What is your tontine called?",
        "wiz_h_nom": "For example: The Bonamoussadi Friends",
        "wiz_f_nom": "Tontine name",
        "wiz_q_montant": "How much does each hand pay?",
        "wiz_h_montant": "One hand is one share. Write the amount each hand pays at every meeting.",
        "wiz_f_montant": "Amount in FCFA",
        "wiz_preview": "Each hand pays {montant}",
        "wiz_q_freq": "How often do you meet?",
        "wiz_q_date": "When is the first meeting?",
        "wiz_pick_date": "Change the date",
        "wiz_create": "Create my tontine",
        "t_per_main": "{montant} per hand · {freq}",
        "t_cycle": "Cycle {n}",
        "t_next": "Next meeting: no. {n}",
        "t_receives": "Receives: {nom}",
        "t_cycle_done": "Everyone has received: the cycle is complete.",
        "act_add_members": "Add the members",
        "act_add_members_sub": "Start by writing the list of members",
        "act_draw": "Draw the order",
        "act_draw_sub": "Who receives first, second…",
        "act_meeting": "Hold the meeting",
        "act_meeting_sub": "Mark who has paid",
        "act_new_cycle": "Start a new cycle",
        "act_new_cycle_sub": "A new draw for everyone",
        "btn_members": "The members",
        "btn_order": "Order of receiving",
        "btn_order_sub": "Who receives, and when",
        "btn_history": "History",
        "btn_history_sub": "Past meetings",
        "btn_delete": "Delete this tontine",
        "del_title": "Delete this tontine?",
        "del_text": "Everything will be erased: members, meetings and payments. This cannot be undone.",
        "del_yes": "Yes, delete",
        "cycle_title": "Start a new cycle?",
        "cycle_text": "The order of receiving will be drawn again.",
        "cycle_yes": "Yes, start",
        "mem_title": "The members",
        "mem_add": "Add a member",
        "mem_empty": "No members yet. Tap “Add a member”.",
        "m_new_title": "New member",
        "m_edit_title": "Edit member",
        "m_name": "Name",
        "m_phone": "WhatsApp phone (optional)",
        "m_phone_hint": "E.g. 6 99 12 34 56",
        "m_mains": "Number of hands",
        "m_save_another": "Save and add another",
        "m_remove": "Remove",
        "m_remove_title": "Remove {nom}?",
        "m_remove_text": "Their hands that have not received yet will be removed from the order.",
        "m_remove_yes": "Yes, remove",
        "s_title": "Meeting no. {n}",
        "s_receives": "Receives today",
        "s_collected": "{collecte} collected out of {attendu}",
        "s_count": "{payes} of {total} have paid",
        "s_hint": "Tap a name to mark their payment.",
        "s_paid": "Paid",
        "s_unpaid": "Not paid",
        "s_remind": "Remind on WhatsApp",
        "s_share": "Send the update on WhatsApp",
        "s_finish": "End the meeting",
        "s_finish_title": "End the meeting?",
        "s_finish_all": "Everyone has paid. The meeting will be saved in the history.",
        "s_finish_unpaid_one": "1 person has not paid yet. End anyway?",
        "s_finish_unpaid_other": "{n} people have not paid yet. End anyway?",
        "s_finish_yes": "Yes, end it",
        "s_done": "Meeting saved",
        "o_title": "Order of receiving",
        "o_empty": "The order has not been drawn yet.",
        "o_draw": "Draw the order",
        "o_redraw": "Draw again",
        "o_redraw_title": "Draw again?",
        "o_redraw_text": "The current order will be replaced.",
        "o_redraw_yes": "Yes, draw again",
        "o_locked": "The draw can no longer be redone: some members have already received.",
        "o_hint": "To change the order, use Move up and Move down.",
        "o_up": "Move up",
        "o_down": "Move down",
        "o_received": "Received",
        "o_next": "Next",
        "o_waiting": "Waiting",
        "o_share": "Send the order on WhatsApp",
        "h_title": "History",
        "h_empty": "No finished meetings yet.",
        "h_received": "{nom} received {montant}",
        "set_title": "Language",
        "set_choose": "Choose the language",
        "set_note": "Your data stays on this phone.",
        "set_version": "Coutiza, version {v}",
        "err_nom_vide": "Write a name.",
        "err_montant_invalide": "Write an amount greater than zero.",
        "err_mains_invalide": "The number of hands must be between 1 and 20.",
        "err_frequence_invalide": "Choose how often you meet.",
        "err_aucun_membre": "Add members first.",
        "err_tirage_impossible": "The draw can no longer be redone.",
        "err_pas_d_ordre": "Draw the order first.",
        "err_cycle_termine": "The cycle is complete.",
        "err_cycle_en_cours": "The cycle is not complete yet.",
        "err_seance_cloturee": "This meeting has already ended.",
        "err_deja_recu": "This person has already received.",
        "err_introuvable": "Not found.",
        "err_inconnue": "Something went wrong. Try again.",
        "wa_header": "Meeting no. {n} – {date}",
        "wa_receives": "Receives: {nom}",
        "wa_collected": "Collected: {collecte} out of {attendu} ({payes}/{total})",
        "wa_paid_title": "✅ Paid:",
        "wa_unpaid_title": "⏳ Still to pay:",
        "wa_all_paid": "🎉 Everyone has paid!",
        "wa_footer": "Sent with Coutiza",
        "wa_order_title": "Order of receiving – cycle {n}",
        "wa_order_received": "received",
        "wa_order_next": "next",
        "wa_reminder": "Hello {nom}, a quick reminder for the tontine “{tontine}”: your contribution "
                       "of {montant} for the meeting on {date} is not marked yet. Thank you!",
    },
}


class Translator:
    """Utilisation : t = Translator("fr"); t("back"); t("s_title", n=3); t.money(5000)."""

    def __init__(self, lang: str = "fr", strict: bool = False) -> None:
        self.lang = lang if lang in STRINGS else "fr"
        self.strict = strict

    def __call__(self, key: str, **kw) -> str:
        texte = STRINGS[self.lang].get(key) or STRINGS["fr"].get(key)
        if texte is None:
            if self.strict:
                raise KeyError(key)
            return key
        return texte.format(**kw) if kw else texte

    def plural(self, base: str, n: int, **kw) -> str:
        un = n == 1 or (self.lang == "fr" and n == 0)
        return self(f"{base}_{'one' if un else 'other'}", n=n, **kw)

    def money(self, montant: int) -> str:
        return format_money(montant)

    def date(self, d: date) -> str:
        return format_date(d, self.lang)

    def freq(self, frequence: str) -> str:
        return self(f"freq_{frequence}")
