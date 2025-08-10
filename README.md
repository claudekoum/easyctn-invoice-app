
# Générateur de factures — Easy CTN

Cette application Streamlit génère une **facture PDF par transaction** à partir d'un fichier Excel (ex. `test_facture.xlsx`). Le format s'inspire du modèle `Sh-00061` fourni.

## Lancer en local
1. Installer Python 3.10+
2. `pip install streamlit reportlab pandas`
3. `streamlit run app.py`

## Utilisation
- Chargez votre fichier Excel (colonnes attendues : `Supplier`, `Date`, `Value of ECTN`, `ECTN Number`, `Draft ECTN`, `State`, `Référence BL`).
- Paramétrez le **préfixe** (ex. `Sh-`) et le **numéro de départ** (ex. `61`).
- Cliquez sur **"Générer les factures (ZIP)"** pour télécharger toutes les factures.

## Déploiement facile
- **En ligne** : [Streamlit Community Cloud](https://streamlit.io/cloud) (gratuit). Uploadez ce dossier.
- **Sous WAMP (Windows/Apache/PHP)** : utilisez un **reverse proxy** Apache vers `localhost:8501` (où tourne Streamlit). Sinon, opter pour une version Flask + `mod_wsgi`.
- **Option Flask/PHP** : si vous préférez, je peux fournir une version **Flask** (Python) ou **PHP (Dompdf)** pour un déploiement 100% WAMP.

## Personnalisation
- Montant des *Processing fees*
- Devise (€ / $CAD)
- Affichage du numéro ECTN dans la ligne item
- Coordonnées émetteur
