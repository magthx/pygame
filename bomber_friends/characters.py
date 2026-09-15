from collections import namedtuple

Character = namedtuple("Character", ["name", "body_color", "outline_color", "accent_color", "accessory"])

CHARACTERS = [
    Character("Rojo", (220, 70, 70), (140, 25, 25), (255, 224, 110), "mohawk"),
    Character("Azul", (60, 110, 230), (25, 55, 150), (255, 224, 110), "cap"),
    Character("Verde", (70, 190, 100), (25, 120, 50), (255, 224, 110), "bandana"),
    Character("Amarillo", (235, 205, 55), (165, 135, 15), (70, 45, 20), "antenna"),
    Character("Morado", (160, 80, 210), (95, 35, 140), (255, 224, 110), "horns"),
    Character("Naranja", (235, 140, 50), (165, 85, 15), (70, 45, 20), "bow"),
]
