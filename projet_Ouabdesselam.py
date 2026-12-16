import os
import sys
import re
import fitz


def trouver_pdfs_recursif(dossier_courant, liste_pdfs):
    for element in os.listdir(dossier_courant):
        chemin_complet = os.path.join(dossier_courant, element)
        if os.path.isdir(chemin_complet):
            trouver_pdfs_recursif(chemin_complet, liste_pdfs)
        elif os.path.isfile(chemin_complet) and element.lower().endswith(".pdf"):
            liste_pdfs.append(chemin_complet)


def extraire_sections_pdf(chemin_pdf):
    doc = fitz.open(chemin_pdf)
    texte_complet = ""
    for page in doc:
        texte_complet += page.get_text("text") + "\n"
    doc.close()

    motif_entete = re.compile(r"^(\d+(?:\.\d+)?[.:]?)\s*(.+)$")

    sections = []
    numero_courant = None
    entete_courante = None
    lignes_texte = []

    for ligne in texte_complet.splitlines():
        ligne_propre = ligne.strip()
        if not ligne_propre:
            continue

        match = motif_entete.match(ligne_propre)
        if match:
            if numero_courant is not None:
                sections.append([
                    numero_courant,
                    entete_courante,
                    "\n".join(lignes_texte).strip()
                ])
            numero_courant = match.group(1)
            entete_courante = match.group(2).strip()
            lignes_texte = []
        else:
            if numero_courant is not None:
                lignes_texte.append(ligne_propre)

    if numero_courant is not None:
        sections.append([
            numero_courant,
            entete_courante,
            "\n".join(lignes_texte).strip()
        ])

    return sections


def generer_fichier_resultat(donnees_pdfs, mots_clefs, nom_fichier_sortie="resultat.txt"):
    mots_clefs_min = [mc.lower() for mc in mots_clefs]
    nb_ajouts = 0

    with open(nom_fichier_sortie, "w", encoding="utf-8") as f_out:
        for chemin_fichier, liste_sections in donnees_pdfs.items():
            for numero, entete, texte in liste_sections:
                entete_min = entete.lower()
                if any(mc in entete_min for mc in mots_clefs_min):
                    print("\n" + "=" * 60)
                    print(f"Fichier : {chemin_fichier}")
                    print(f"Entête  : {numero} {entete}")
                    print(f"Texte   :\n{texte}")
                    print("=" * 60)

                    reponse = input("Ajouter cette section au résultat ? (o/n) : ").strip().lower()
                    if reponse in ("o", "oui", "y", "yes"):
                        f_out.write(f"[Source : {chemin_fichier}]\n")
                        f_out.write(f"{entete}\n")
                        f_out.write(f"{texte}\n\n")
                        nb_ajouts += 1
                        print("-> Section ajoutée.")
                    else:
                        print("-> Section ignorée.")

    print(f"\nTerminé ! {nb_ajouts} section(s) enregistrée(s) dans '{nom_fichier_sortie}'.")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage : python projet_Ouabdesselam.py <répertoire> <mot-clef1> [mot-clef2 ...]")
        sys.exit(1)

    repertoire_racine = sys.argv[1]
    mots_clefs = sys.argv[2:]

    if not os.path.isdir(repertoire_racine):
        print(f"Erreur : le répertoire '{repertoire_racine}' n'existe pas.")
        sys.exit(1)

    fichiers_pdf = []
    trouver_pdfs_recursif(repertoire_racine, fichiers_pdf)

    dictionnaire_donnees = {}
    for chemin in fichiers_pdf:
        chemin_propre = os.path.normpath(chemin)
        dictionnaire_donnees[chemin_propre] = extraire_sections_pdf(chemin_propre)

    generer_fichier_resultat(dictionnaire_donnees, mots_clefs, "resultat.txt")