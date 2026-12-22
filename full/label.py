# the wine label (a small joke for people who look closely)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pathlib, random
H = pathlib.Path(__file__).parent; F = lambda n, s: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', s); R = random.Random(1)
im = Image.new('RGB', (900, 760), (232, 222, 198)); d = ImageDraw.Draw(im)
for _ in range(26000): x, y = R.randrange(900), R.randrange(760); k = R.randint(-9, 6); d.point((x, y), (232 + k, 222 + k, 198 + k))
ink, red = (52, 38, 30), (122, 24, 28); d.rectangle((28, 28, 871, 731), outline=ink, width=5); d.rectangle((42, 42, 857, 717), outline=red, width=2)
c = lambda y, s, f, col=ink: d.text((450, y), s, font=f, fill=col, anchor='mm')
c(120, 'GRAND VIN', F('georgia', 40)); c(265, 'Château', F('georgiai', 96)); c(385, 'NULL', F('georgiab', 170), red); d.line((250, 500, 650, 500), fill=ink, width=3); c(550, 'Appellation Database Contrôlée', F('georgiai', 38)); c(630, '1970', F('georgiab', 64)); c(690, '75 cl', F('georgia', 28))
im.filter(ImageFilter.GaussianBlur(.6)).save(H / 'label.png')
