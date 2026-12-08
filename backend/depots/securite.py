"""Vérification du code de retrait.

Le code est généré par le module `colis` lors de l'enregistrement. Ce module ne
le génère jamais : il le compare à la valeur saisie par le responsable du
relais, puis le module de retrait l'invalide.

Deux précautions sont prises ici :

1. **Normalisation.** Le code est recopié à la main depuis un SMS ou un écran.
   Les espaces, les tirets et la casse ne doivent pas faire échouer un retrait
   légitime.
2. **Comparaison en temps constant.** `secrets.compare_digest` met toujours le
   même temps à répondre, que les codes diffèrent au premier ou au dernier
   caractère. Un `==` classique s'arrête au premier caractère différent, ce qui
   permet en théorie de deviner un code caractère par caractère en mesurant le
   temps de réponse de l'API.
"""

import secrets

# Caractères de confort ajoutés par les humains à la saisie, sans valeur.
SEPARATEURS = (" ", "-", "_", ".", "\t")


def normaliser_code(valeur):
    """Met un code saisi sous sa forme canonique : majuscules, sans séparateur.

    Retourne une chaîne vide pour une valeur absente ou non textuelle, ce qui
    garantit que `codes_correspondent` la refusera.
    """
    if not isinstance(valeur, str):
        return ""

    code = valeur.strip().upper()
    for separateur in SEPARATEURS:
        code = code.replace(separateur, "")
    return code


def codes_correspondent(code_saisi, code_attendu):
    """Indique si le code saisi correspond au code attendu.

    Un code vide ou absent est toujours refusé : sans cette garde, deux chaînes
    vides seraient considérées comme identiques et un colis dont le code n'a pas
    été généré pourrait être retiré sans code.
    """
    saisi = normaliser_code(code_saisi)
    attendu = normaliser_code(code_attendu)

    if not saisi or not attendu:
        return False

    return secrets.compare_digest(saisi, attendu)
