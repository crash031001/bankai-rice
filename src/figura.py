"""El espadachín (dibujo original, de espaldas) como SVG de 600x1020.
Lo usan la ilustración de la terminal y la animación, así siempre son el mismo."""
import subprocess

TINTA = "#0a080b"


def svg(acento="#e8919d", papel="#f4e8ea", roca=True, parte=None):
    """parte: None (todo), "cola", "cuerpo" o "pelo" (capas que la animación mueve por separado)."""
    A, P, T = acento, papel, TINTA

    def forma(d, relleno=T, trazo="none", ancho=0, alfa=1, extra=""):
        return (f'<path d="{d}" fill="{relleno}" stroke="{trazo}" stroke-width="{ancho}" opacity="{alfa}" '
                f'stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def linea(d, color=P, ancho=1.6, alfa=.5):
        return forma(d, "none", color, ancho, alfa)

    s = []
    # ---- vaina a la izquierda, con su cordón ----
    s += [forma("M270 612 C232 640 176 690 112 722 C106 728 110 739 120 737 C188 712 248 668 290 632 Z"),
          linea("M122 728 C180 704 236 668 280 628", P, 1.5, .55),
          forma("M108 720 L124 714 L134 732 L116 740 Z", A),
          linea("M214 668 C196 690 204 712 182 730 M222 664 C216 694 232 706 222 738", A, 3.5, 1)]

    # ---- cola del haori al viento, rasgada ----
    ini_cola = len(s)
    s += [forma("M272 600 C240 640 214 676 168 704 L196 704 C170 730 146 742 108 752 C140 756 160 752 184 744 "
                "C168 768 152 782 128 800 C174 796 204 778 224 760 L214 800 C240 786 254 766 262 746 "
                "L268 792 C282 760 290 720 300 660 Z"),
          linea("M270 614 C250 656 218 694 182 714 M282 640 C270 690 250 732 224 758", P, 1.4, .38)]

    fin_cola = len(s)

    # ---- hakama con pliegues ----
    s += [forma("M270 620 L356 620 C368 668 378 706 388 744 C398 790 408 826 418 858 L396 852 L388 864 L372 854 "
                "L356 866 C344 810 330 760 316 716 C304 764 292 812 278 868 L262 856 L250 870 L236 858 L212 866 "
                "C226 816 238 770 248 730 C254 690 260 652 270 620 Z"),
          linea("M290 640 C282 710 268 780 250 848 M306 644 C300 704 290 768 270 846 "
                "M334 642 C344 708 362 780 378 846 M350 650 C364 710 384 782 402 842", P, 1.3, .34),
          linea("M316 660 L316 714", P, 1.6, .5),
          linea("M357 626 C372 700 394 786 416 854", A, 2.4, .85)]

    # ---- pies: tabi y sandalias de paja ----
    for d in ("M226 862 L268 860 L266 884 C250 890 232 890 220 884 Z", "M366 860 L408 858 C416 868 420 878 414 884 C398 890 378 890 368 882 Z"):
        s.append(forma(d))
    s += [linea("M222 886 L268 886 M366 886 L418 884", P, 3, .8),
          linea("M230 868 L262 876 M262 866 L232 880 M374 866 L406 876 M404 864 L374 878", A, 2.2, .9)]

    # ---- torso y hombros ----
    s += [forma("M292 462 C272 468 252 474 240 488 C252 530 262 572 268 620 L358 620 C362 568 372 526 386 486 "
                "C372 472 352 466 332 462 C326 478 300 478 292 462 Z"),
          linea("M313 484 C312 524 314 566 313 606", P, 1.6, .45),
          linea("M262 500 C276 540 280 580 278 614 M366 498 C350 540 346 578 348 612", P, 1.3, .3),
          linea("M332 464 C354 468 374 474 386 488 C374 524 366 560 360 606", A, 2.6, .9)]

    # ---- emblema propio en la espalda: aro a pincel cruzado por un tajo ----
    s += [forma("M327 516 A18 18 0 1 0 331 534", "none", A, 3.6),
          linea("M295 546 L334 512", A, 3, 1), linea("M298 543 L330 515", P, 1, .9)]

    # ---- manga izquierda, amplia y agitada ----
    s += [forma("M248 480 C224 496 204 530 190 566 C176 590 152 602 122 608 C142 620 160 620 176 616 "
                "C166 634 152 646 134 658 C164 658 188 648 204 634 L200 662 C220 648 232 632 240 612 "
                "C250 590 262 566 270 548 C268 520 262 496 248 480 Z"),
          linea("M244 494 C228 540 206 580 168 604 M256 520 C242 566 222 606 200 636", P, 1.4, .36)]

    # ---- empuñadura trenzada (asoma por encima del puño) ----
    s += [forma("M424 632 L440 627 L453 688 L439 691 Z"),
          linea("M427 638 L439 646 M438 636 L429 646", A, 2.4, 1),
          forma("M422 630 L439 624 L441 634 L425 639 Z", A)]

    # ---- brazo de la espada: manga, vendas y mano ----
    s += [forma("M374 478 C396 492 410 522 418 550 C428 570 438 586 452 604 L436 602 L440 622 L424 612 "
                "L418 634 C408 616 398 604 388 596 C378 570 368 540 362 512 Z"),
          forma("M406 594 C416 612 422 636 428 660 L446 654 C440 628 434 606 424 588 Z"),
          linea("M413 614 L433 606 M417 626 L437 618 M421 638 L441 630 M424 650 L444 642", P, 2, .6),
          forma("M426 656 C422 668 428 684 440 686 C452 686 456 674 450 662 L446 652 Z"),
          linea("M430 668 L448 664 M432 676 L450 672", P, 1.3, .55),
          linea("M380 482 C398 496 410 524 418 548 C428 570 438 586 450 602", A, 2.6, .9)]

    # ---- obi con nudo y cintas largas ----
    s += [forma("M266 606 C296 614 330 614 360 606 L362 628 C330 638 296 638 264 628 Z", A),
          linea("M268 617 C298 625 330 625 360 617", T, 1.6, .7),
          forma("M272 610 C258 606 250 620 258 630 C268 640 284 632 282 620 Z", A, T, 2),
          forma("M262 626 C234 636 214 660 178 664 C196 670 206 670 216 668 C206 678 194 684 180 688 C214 688 244 668 270 636 Z", A),
          forma("M272 632 C262 660 236 686 228 718 C240 708 248 700 254 694 L252 716 C266 690 280 662 284 636 Z", A)]

    # ---- katana: guarda y hoja curva con línea de temple ----
    s += [forma("M424 694 C426 684 456 678 462 688 C460 698 430 704 424 694 Z", T, A, 3.4),
          forma("M438 697 L452 694 L458 704 L444 708 Z", P),
          forma("M444 706 C466 766 500 846 548 912 C558 924 570 940 576 958 C558 948 544 934 534 920 "
                "C492 854 462 780 439 708 Z", T, P, 1.6),
          linea("M450 716 C472 778 504 846 546 914 C552 924 562 938 570 950", P, 2.6, .95)]

    # ---- cuello, cabeza y pelo ----
    s += [forma("M301 440 L325 440 L330 470 C320 478 306 478 296 470 Z"),
          forma("M292 462 L306 448 L313 470 L320 448 L334 462 C326 478 300 478 292 462 Z", T, P, 1.6, 1),
          forma("M313 388 C336 388 348 406 346 428 C346 444 340 454 336 466 L332 452 L325 470 L320 454 L312 468 "
                "L307 452 L297 466 L295 450 L284 458 C280 440 278 420 284 408 C289 395 300 388 313 388 Z"),
          linea("M318 394 C334 400 342 414 341 434", A, 2.2, .85),
          linea("M300 398 C292 414 290 432 294 448 M316 392 C308 414 308 434 312 452", P, 1.1, .3)]

    # ---- coleta larga al viento, en mechones ----
    ini_pelo = len(s)
    s += [forma("M300 392 C268 366 232 372 204 392 C176 412 146 416 104 396 C124 422 146 434 170 436 "
                "C142 448 116 448 80 436 C108 466 144 474 176 466 C160 484 138 496 112 502 C152 510 190 496 212 478 "
                "C204 496 192 510 176 522 C214 516 240 494 254 470 C266 446 280 426 302 414 Z"),
          forma("M292 386 C262 350 214 342 176 358 C200 358 216 364 228 372 C202 372 182 380 164 392 "
                "C204 386 244 388 286 404 Z"),
          linea("M290 398 C252 388 220 402 192 424 C166 440 138 444 108 438 M284 410 C252 420 232 446 204 464 "
                "C186 478 166 488 142 494", P, 1.2, .34),
          # cinta del pelo
          forma("M292 386 C302 382 312 388 308 398 L298 414 C290 410 286 398 292 386 Z", A),
          forma("M294 394 C262 392 244 372 212 370 C226 378 230 384 234 390 C220 388 208 390 196 396 "
                "C232 398 258 410 294 406 Z", A),
          forma("M296 406 C276 424 270 448 246 460 C262 458 270 454 276 450 L272 466 C290 450 296 428 304 412 Z", A)]

    fin_pelo = len(s)

    if roca:
        s += [forma("M0 1020 L0 934 L58 926 L96 906 L134 896 L152 870 L188 884 L236 886 L262 880 L304 890 L366 884 "
                    "L414 884 L440 874 L478 902 L508 920 L556 928 L600 942 L600 1020 Z"),
              linea("M152 870 L140 912 L128 956 M188 884 L198 920 M304 890 L316 922 L322 962 M440 874 L446 920 "
                    "L458 970 M508 920 L494 948 M96 906 L104 934", P, 2, .6),
              linea("M58 926 L96 906 L134 896 L152 870 L188 884 L236 886 M414 884 L440 874 L478 902 L508 920 L556 928", A, 2.6, .8)]

    if parte == "cola":
        s = s[ini_cola:fin_cola]
    elif parte == "pelo":
        s = s[ini_pelo:fin_pelo]
    elif parte == "cuerpo":
        s = s[:ini_cola] + s[fin_cola:ini_pelo] + s[fin_pelo:]

    return f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="1020" viewBox="0 0 600 1020">{"".join(s)}</svg>'


def png(destino, ancho, acento, papel):
    """Rasteriza a PNG (ancho en píxeles)."""
    subprocess.run(["rsvg-convert", "-w", str(ancho), "-o", str(destino)], input=svg(acento, papel).encode(), check=True)
