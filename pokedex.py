import sys
import asyncio
import secrets
from typing import Final
from PySide6 import QtWidgets
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from dataclasses import dataclass
import aiohttp

# The asyncio.run() calls during button callbacks blocks the UI thread

POKEAPI: Final[str] = "https://pokeapi.co/api/v2/pokemon/"

# Because I'm an old man
MIN_POKEMON_ID: Final[int] = 1 # Bulbasaur
MAX_POKEMON_ID: Final[int] = 151 # Mew

@dataclass
class Pokemon():
    id: int
    name: str
    sprite: bytes

async def get_pokemon(id: int) -> Pokemon:
    async with aiohttp.ClientSession() as session:
        async with session.get(f"https://pokeapi.co/api/v2/pokemon/{id}") as response:
            assert response.status == 200
            data = await response.json()

        async with session.get(data["sprites"]["front_default"]) as response:
            # Read the raw bytes
            sprite = await response.content.read()

    return Pokemon(
        id = data["id"],
        name = data["name"],
        sprite = sprite
    )

async def get_remote_pixmap(url: str) -> QPixmap:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            assert response.status == 200
            return QPixmap(await response.text())

class PokedexWidget(QtWidgets.QWidget):

    def __init__(self, pokemon: list[Pokemon]):
        super().__init__()

        self._pokemon = pokemon

        # Image
        self._pixmap = QPixmap()
        self.label_image = QtWidgets.QLabel(self)
        self.label_image.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_image.setMinimumSize(1, 1)
        self.label_image.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Ignored,
            QtWidgets.QSizePolicy.Policy.Ignored,
        )

        # Info
        self.label_info = QtWidgets.QLabel(self)
        self.label_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_info.setSizePolicy(
            QtWidgets.QSizePolicy.Policy.Preferred,
            QtWidgets.QSizePolicy.Policy.Fixed,
        )

        self.layout_info = QtWidgets.QHBoxLayout()
        self.layout_info.addWidget(self.label_info)

        # Navigation
        self.button_back = QtWidgets.QPushButton(self)
        self.button_back.clicked.connect(self.back)
        self.button_back.setText("Previous")

        self.button_forward = QtWidgets.QPushButton(self)
        self.button_forward.clicked.connect(self.forward)
        self.button_forward.setText("Next")

        self.layout_navigation = QtWidgets.QHBoxLayout()
        self.layout_navigation.addWidget(self.button_back)
        self.layout_navigation.addWidget(self.button_forward)

        # Main
        self.layout_main = QtWidgets.QVBoxLayout(self)
        self.layout_main.addWidget(self.label_image)
        self.layout_main.addLayout(self.layout_info)
        self.layout_main.addLayout(self.layout_navigation)

    def back(self):
        self.load_pokemon(self._current_id-1)

    def forward(self):
        self.load_pokemon(self._current_id+1)

    def enable_debug_layout(self, enabled: bool = True):
        """Color label backgrounds to visualize layout margins and spacing."""
        colors = {
            self.label_image: "#ffcccc",
            self.label_info: "#ccffcc",
        }
        for label, color in colors.items():
            label.setStyleSheet(f"background-color: {color};" if enabled else "")

    def load_pokemon(self, id: int):
        pokemon = self._pokemon[id-1] # PokeAPI IDs are 1-indexed
        self._current_id = pokemon.id

        self._pixmap = QPixmap()
        self._pixmap.loadFromData(pokemon.sprite)

        self._update_image()
        self.label_info.setText(f"{pokemon.id} : {str.capitalize(pokemon.name)}")

        self.button_back.setDisabled(self._current_id == MIN_POKEMON_ID)
        self.button_forward.setDisabled(self._current_id == MAX_POKEMON_ID)

    def _update_image(self):
        if self._pixmap.isNull():
            return

        self.label_image.setPixmap(
            self._pixmap.scaled(
                self.label_image.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )

    def _update_font(self):
        point_size = max(8, self.height() // 20)
        for widget in (self.label_info, self.button_back, self.button_forward):
            font = widget.font()
            font.setPointSize(point_size)
            widget.setFont(font)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_image()
        self._update_font()

async def main():

    pokemon: Final[list[Pokemon]] = await asyncio.gather(*(get_pokemon(i) for i in range(MIN_POKEMON_ID, MAX_POKEMON_ID+1)))

    app = QtWidgets.QApplication([])

    widget = PokedexWidget(pokemon=pokemon)
    widget.resize(400, 500)
    widget.setFixedSize(400, 500)
    widget.load_pokemon(secrets.choice(pokemon).id) # Load random pokemon
    # widget.enable_debug_layout()  # uncomment to visualize margins/spacing
    widget.show()


    sys.exit(app.exec())


if __name__ == "__main__":
    asyncio.run(main())
