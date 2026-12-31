"""Use the pinned p4a SDL2 build steps with the same pygame-ce source as Windows."""
from pythonforandroid.recipes.pygame import Pygame2Recipe


class CommunityPygame(Pygame2Recipe):
    # p4a runs setup.py with its own host interpreter, separate from the build venv.
    hostpython_prerequisites = ["setuptools==80.9.0", "Cython==3.1.3"]
    patches = ["arm64-compiler.patch", "sdl2-backend.patch"]
    version = "2.5.8"
    url = ("https://files.pythonhosted.org/packages/26/2d/"
           "0f942ec31d558a6a1f2fd0df9965ff0055f165ed5b8d36f6509b1f3768a2/"
           "pygame_ce-2.5.8.tar.gz")
    sha256sum = "3c8e69088ead310037972c391306ea58e74d7296b35d1890067749235fd554ba"


recipe = CommunityPygame()
