'''!
@author: Mareme
@version: 20261120
Constantes décrivant le format du fichier XML de sauvegarde
'''

## Balise racine du fichier
ROOT_TAG = "epi_backup"

## Version du format
VERSION = "1"

## (nom de la ressource dans l'API = nom de la section XML, nom d'un élément)
## L'ordre est celui des dépendances (clés étrangères) : à respecter à l'import
RESOURCES = (
    ("manufacturers", "manufacturer"),
    ("types", "type"),
    ("models", "model"),
    ("users", "user"),
    ("materials", "material"),
    ("controls", "control"),
)