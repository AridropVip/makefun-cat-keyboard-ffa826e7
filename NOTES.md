# NOTES — u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7

- Bounty: Deny Everything: The Cat on the Keyboard
- Deadline: 2026-12-21 00:50 WIB
- Judul usulan: Me? Never.
- Repo usulan: AridropVip/makefun-cat-keyboard-ffa826e7
- Cap: /output/entry.png; PNG/JPEG maks 1 MiB, maks 1024x1024

## Pendekatan

`main.py` prosedural stdlib saja (tanpa PIL): lukis bentuk terisi di kanvas 2048x2048, downscale box 2x ke 1024x1024, encode PNG via zlib, tulis `/output/entry.png` (fallback lokal `./output/`). Kucing oranye besar close-up duduk di keyboard, satu kaki depan tetap menekan tombol emas menyala (J/K/L), kaki lain terangkat telapak ke kamera (gestur denial, beans pink), halo miring, mata besar melirik menyamping ke atas, alis terangkat khawatir, mulut 'o' kecil, keringat dingin, monitor hijau menyala berisi gibberish ASDFGHJKL;;;; QWERTY..., bubble "ME? NEVER." Terbaca di thumbnail.

## Validasi lokal

LULUS: `python3 main.py` exit 0 (~8,7 dtk lokal); `output/entry.png` PNG 1024x1024, 46.184 byte (gate maks 1.048.576 byte, maks 1024x1024); deterministik 2x jalan byte sama (sha256 df2a45649ca89945...); dicek visual full-size: wajah/ekspresi denial, paw di tombol, gibberish layar, dan bubble terbaca jelas.
