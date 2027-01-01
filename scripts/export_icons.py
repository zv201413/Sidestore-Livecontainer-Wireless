"""Export native application icons from the approved 1024px artwork."""
from pathlib import Path
from PIL import Image


def export(directory):
    directory = Path(directory)
    with Image.open(directory / 'lc-wireless.png') as source:
        source = source.convert('RGBA')
        for size in (48, 256):
            source.resize((size, size), Image.Resampling.LANCZOS).save(directory / f'lc-wireless-{size}.png')
        source.save(directory / 'lc-wireless.ico', format='ICO',
                    sizes=[(size, size) for size in (16, 24, 32, 48, 64, 128, 256)])
        source.save(directory / 'lc-wireless.icns', format='ICNS')


if __name__ == '__main__':
    export(Path(__file__).resolve().parents[1] / 'assets/icons')
