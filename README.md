# Coutiza (V1)

Le carnet numérique d'une tontine : qui a payé, qui reçoit, et le point envoyé sur WhatsApp.
Pensé pour la trésorière et la secrétaire ; les membres sont informés par WhatsApp.

## Ce que fait la V1

- Créer une tontine en 4 étapes (nom, montant par main, fréquence, première date)
- Membres avec nombre de mains (une main = une part), téléphone facultatif
- Ordre de passage : tirage au sort, ajustement manuel, cycles successifs
- Réunion : un toucher sur un nom = payé / pas payé, total collecté en direct
- Messages WhatsApp prêts à envoyer (point de la réunion, ordre de passage, rappel individuel)
- Historique des réunions, français et anglais, 100 % hors-ligne

Pas de paiement dans l'application (volontairement) : Coutiza tient le registre.

## Structure

```
main.py                     point d'entrée
coutiza/
  config.py  utils.py  i18n.py  db.py
  services/tontines.py      toute la logique métier (sans interface, testée)
  services/whatsapp.py      textes et liens WhatsApp
  ui/                       thème, composants, navigation
  ui/views/                 un fichier par écran
tests/test_services.py      24 tests de la logique
.github/workflows/build-apk.yml   compilation de l'APK sur GitHub
```

## Essayer sur ordinateur

```bash
pip install -r requirements.txt
python main.py                       # fenêtre de bureau
flet run -d -p 8550 main.py          # ou dans le navigateur
python -m unittest discover -s tests -v
```

## Obtenir l'APK avec GitHub (sans rien installer)

1. Créez un dépôt GitHub et envoyez-y tout le contenu de ce dossier.
2. Onglet **Actions** > **Construire l'APK Android** > **Run workflow**.
3. Attendez 10 à 20 minutes. L'APK est dans **Artifacts** (`coutiza-apk`) en bas de la page de l'exécution.
4. Envoyez l'APK sur un téléphone Android et installez-le (autoriser les sources inconnues).

## Notes importantes

- Les données sont **sur le téléphone** (SQLite). Pas de serveur en V1 : si le téléphone est perdu,
  les données le sont aussi. La sauvegarde est la première chose à ajouter (V1.1).
- Ne publiez pas la version web en ligne : elle partagerait une seule base entre tous les visiteurs.
- Flet est volontairement figé (`flet==0.28.3`) pour que le code reste stable.
