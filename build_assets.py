#!/usr/bin/env python3
"""Tạo ảnh nằm SẴN TRÊN KINDLE (ảnh gia đình không lên GitHub).
Dùng:  python3 build_assets.py family.jpg --out ../kindle/kdash"""
import argparse, os
from PIL import Image, ImageOps
import common as C


def crop_to(img, w, h, cx, cy):
    iw, ih = img.size
    r = w / h
    cw, ch = (iw, int(iw / r)) if iw / ih < r else (int(ih * r), ih)
    x0 = min(max(int(cx * iw - cw / 2), 0), iw - cw)
    y0 = min(max(int(cy * ih - ch / 2), 0), ih - ch)
    return img.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.Resampling.LANCZOS)


def prep(img):
    g = ImageOps.autocontrast(ImageOps.grayscale(img), cutoff=1)
    return g.point(lambda v: int(255 * (v / 255) ** 0.85))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("photo")
    ap.add_argument("--out", default="../kindle/kdash")
    ap.add_argument("--photo-cx", type=float, default=0.47)
    ap.add_argument("--photo-cy", type=float, default=0.5)
    ap.add_argument("--rest-cx", type=float, default=0.5)
    ap.add_argument("--rest-cy", type=float, default=0.39)
    ap.add_argument("--preview-dir", default=None)
    a = ap.parse_args()
    for sub in ("img", "clock", "battery"):
        os.makedirs(os.path.join(a.out, sub), exist_ok=True)
    src = ImageOps.exif_transpose(Image.open(a.photo)).convert("RGB")

    panel = prep(crop_to(src, C.PHOTO_W, C.H, a.photo_cx, a.photo_cy))
    C.save_png(C.rotate_img(panel), os.path.join(a.out, "img/photo.png"), dither=True)
    rest = prep(crop_to(src, C.W, C.H, a.rest_cx, a.rest_cy))
    C.save_png(C.rotate_img(rest), os.path.join(a.out, "img/rest.png"), dither=True)
    if a.preview_dir:
        os.makedirs(a.preview_dir, exist_ok=True)
        C.save_png(panel, os.path.join(a.preview_dir, "photo_landscape.png"), dither=True)
        C.save_png(rest, os.path.join(a.preview_dir, "rest_landscape.png"), dither=True)

    for h in range(24):
        for m in range(60):
            C.save_png(C.rotate_img(C.clock_strip(h, m)), os.path.join(a.out, f"clock/{h:02d}{m:02d}.png"))
    for lv in range(101):
        C.save_png(C.rotate_img(C.battery_strip(lv, False)), os.path.join(a.out, f"battery/bat_{lv}.png"))
        C.save_png(C.rotate_img(C.battery_strip(lv, True)), os.path.join(a.out, f"battery/bat_{lv}_c.png"))

    # hộp thông báo thoát (giữa màn hình)
    EW, EH = 560, 200
    ex = Image.new("L", (EW, EH), 255)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(ex)
    dr.rectangle((0, 0, EW - 1, EH - 1), outline=0, width=6)
    dr.rectangle((10, 10, EW - 11, EH - 11), outline=0, width=2)
    dr.text((EW // 2, 52), "THOÁT DASHBOARD?", font=C.font("b", 34), fill=0, anchor="mm")
    dr.text((EW // 2, 104), "Bấm nút nguồn thêm 1 lần nữa", font=C.font("m", 24), fill=0, anchor="mm")
    dr.text((EW // 2, 136), "trong 15 giây để về giao diện đọc sách.", font=C.font("m", 24), fill=0, anchor="mm")
    dr.text((EW // 2, 174), "Không bấm gì: dashboard tiếp tục chạy", font=C.font("m", 17), fill=85, anchor="mm")
    C.save_png(C.rotate_img(ex), os.path.join(a.out, "img/exit.png"))
    if a.preview_dir:
        C.save_png(ex, os.path.join(a.preview_dir, "exit_landscape.png"))
    EXIT_RECT = ((C.W - EW) // 2, (C.H - EH) // 2, EW, EH)

    px, py, _, _ = C.rect_to_portrait((0, 0, C.PHOTO_W, C.H))
    ix, iy, _, _ = C.rect_to_portrait((C.INFO_X, 0, C.INFO_W, C.H))
    cx, cy, _, _ = C.rect_to_portrait(C.CLOCK_RECT)
    bx, by, _, _ = C.rect_to_portrait(C.BATT_RECT)
    ex_x, ex_y, _, _ = C.rect_to_portrait(EXIT_RECT)
    with open(os.path.join(a.out, "layout.env"), "w", newline="\n") as f:
        f.write(f"# Sinh tự động bởi build_assets.py (KDASH_ROTATE={C.ROTATE}) - đừng sửa tay\n")
        for k, v in dict(PHOTO_X=px, PHOTO_Y=py, INFO_X=ix, INFO_Y=iy, CLOCK_X=cx, CLOCK_Y=cy, BAT_X=bx, BAT_Y=by, EXIT_X=ex_x, EXIT_Y=ex_y).items():
            f.write(f"{k}={v}\n")
    print("xong ->", a.out)


if __name__ == "__main__":
    main()
