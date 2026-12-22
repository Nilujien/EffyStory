# Scènes 3D du livre

Sources Blender (Python) des films de `media/`. Le site n'en a pas besoin pour fonctionner.

À lancer depuis ce dossier, avec Python 3.13 :

1. `pip install bpy==5.2.6 scikit-image scipy pillow imageio-ffmpeg`
2. Extraire le paquet npm `ara3d-data` (données MakeHuman, licence CC0) dans `assets/ara/`.
3. `python eye.py`, puis recadrer `eye.png` et le retourner verticalement (reflet de l'œil).
4. `python anim.py 1` (de 1 à 6), puis `python enc.py 1`.

`cast.py` décrit Effy, Mamie, Papi et le directeur, `eleph.py` l'éléphant, `scenes.py` les six décors.
