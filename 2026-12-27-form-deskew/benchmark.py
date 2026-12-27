"""Deterministic generated forms, no external images or personal information."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from deskew import correct, estimate, ink


def form(angle, style=0):
    page = Image.new("L", (580, 760), 255)
    pen = ImageDraw.Draw(page)
    pen.text((42, 32), "SAMPLE   /   STOCK RECEIPT", 10, font_size=24)
    for i in range(17):
        y = 100 + i * 36
        pen.text((40, y), f"PK-{i:03}     Paper stock    {12+i} units     PKR {(i+1)*250}", 25,
                 font_size=17)
        if style == 1:
            pen.line((35, y+24, 540, y+24), 110, 2)
    page = page.rotate(angle, expand=True, fillcolor=255, resample=Image.Resampling.BICUBIC)
    if style == 2:
        shade = np.linspace(0, 95, page.width)
        noise = np.random.default_rng(27).normal(0, 6, page.size[::-1])
        gray = np.clip(np.asarray(page) - shade + noise, 0, 255).astype("uint8")
        page = Image.fromarray(gray).filter(ImageFilter.GaussianBlur(.6))
    return page


def pca(page):
    y, x = np.nonzero(ink(page))
    _, axes = np.linalg.eigh(np.cov([x, y]))
    return np.degrees(np.arctan2(axes[1, 1], axes[0, 1]) + np.pi/4) % 90 - 45


if __name__ == "__main__":
    errors = []
    for style in range(3):
        for angle in [-12, -8.4, -4, -1.7, 0, 2.3, 5, 9.8, 12]:
            page = form(angle, style)
            rotation = estimate(page)
            if rotation is not None:
                errors.append([abs(angle), abs(angle+pca(page)), abs(angle+rotation)])
    print("accepted", len(errors), "/ 27")
    print("MAE on accepted: unchanged / PCA / bands", np.mean(errors, axis=0).round(3))
    page = form(9.8, 2)
    result = correct(page, estimate(page))
    board = Image.new("RGB", (900, 620), "#122332")
    for i, (image, title) in enumerate([(page, "Input  +9.8 deg"), (result, "Corrected")]):
        image.thumbnail((420, 530))
        board.paste(image, (225 + i*450 - image.width//2, 60))
        ImageDraw.Draw(board).text((35 + i*450, 15), title, "white", font_size=22)
    board.save("comparison.png")
