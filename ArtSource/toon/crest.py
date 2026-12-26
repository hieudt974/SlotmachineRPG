"""Rowan's plume, one drawing for all his pictures (sprite, march, card, cut-in, app icon), after the concept the user gave on 2026-12-26
(Concept/Rowan_v02/rowan_f3.webp): two thick locks out of a flat holder, the tail flicks up, three tones and dark cuts between the hairs.
Origin = the middle of the holder, the plume of the sprite is about 125 wide and 60 high. col, st: colour and outline of the form."""
from kit import *

# traced from the concept in its own pixels: 10.5 of them are one unit, the holder is at (1204, 693)
BODY = ("M1360,700 C1400,560 1404,470 1378,360 C1330,190 1150,72 935,72 C760,72 600,150 500,268 C480,296 466,316 452,342 C370,386 316,452 284,530 C250,618 196,712 78,722"
        " C96,836 210,920 345,920 C410,920 465,908 512,888 L535,945 C620,880 700,790 800,718 C870,680 930,668 985,668 L1100,740Z")
TOP_LIGHT = "M830,118 C940,40 1250,80 1380,330 L1335,455 C1290,330 1130,150 830,118Z"
TOP_SHADE = "M1030,190 C1150,250 1235,370 1192,525 L1190,720 H1420 V430 L1335,455 C1290,330 1190,235 1030,190Z"
LOW_LIGHT = "M120,757 C250,735 300,660 350,615 C450,510 580,430 740,405 C690,388 630,383 575,390 C640,335 740,298 850,297 C680,250 460,250 340,430 C250,580 230,690 60,700Z"
LOW_SHADE = "M630,550 C690,520 740,510 790,508 L1010,560 V760 L535,1000 C555,800 600,690 670,600 C690,588 715,575 740,567 C705,552 670,548 630,550Z"
LOW_DARK = "M120,757 C270,810 410,750 500,695 C560,655 610,622 670,600 C605,685 570,760 545,830 L520,960 H40 V757Z"
CUTS = ("M440,330 L560,258 C700,215 870,215 1000,338 C850,275 670,275 480,372Z", "M1070,393 C1150,455 1185,520 1204,640 H1140 C1142,520 1112,450 1070,393Z",
        "M785,508 C930,488 1030,540 1090,630 L1005,650 C950,575 870,525 785,508Z", "M602,702 C560,760 532,815 500,860 L535,950 L563,873 C566,810 580,755 602,702Z")
# from behind, traced from the user's concept Concept/Rowan_v02/rowan_back_f1.webp in its pixels: 3.6 of them are one unit, (577, 357) is the top of the helmet.
# It grows up from behind the helmet, curls over (the curl on the right) and two locks fall down over the helmet
BK = ("M469,350 C470,262 532,198 596,198 C645,198 680,232 686,272 C702,294 706,334 690,372 L684,392 L632,362 C628,412 635,440 632,465 C628,500 612,520 594,521 C572,552 535,571 500,571 C487,571 483,569 488,563"
      " C498,553 503,540 505,526 C490,526 472,525 464,518 C482,502 494,478 490,450 C484,420 469,395 469,350Z")
BK_SHADE = ("M593,310 C572,335 566,370 564,400 C558,435 540,470 486,505 C505,500 525,500 544,490 C535,515 505,540 498,565 C540,560 575,540 584,515 L594,454 L602,505 C620,485 624,450 620,420 L618,350 H611 C610,390 615,420 608,448 C600,425 586,380 584,355 C584,335 588,322 593,310Z",
            "M692,305 C680,286 655,285 640,288 C618,293 608,320 610,350 C611,380 612,400 617,412 L625,400 V370 C620,340 632,325 648,325 C664,325 671,342 669,362 L672,396 H700 V340Z")
BK_DEEP = ("M519,350 C500,375 494,405 496,430 L500,470 C512,440 512,400 519,350Z", "M582,298 C586,262 610,240 638,239 C655,239 665,243 671,248 L684,270 C665,256 645,256 635,257 C610,258 592,275 582,298Z")
BK_LIT, BK_SHINE = "M556,485 C545,500 525,515 515,527 C512,545 505,558 498,565 C525,550 550,520 556,485Z", "M548,254 C540,246 525,256 516,276 C508,292 503,308 511,313 C520,317 528,300 534,287 C542,275 551,264 548,254Z"
BK_CUTS = ("M544,490 C525,505 500,514 476,515 L470,526 H505 L515,527 C524,519 535,509 544,490Z", "M594,454 C597,475 590,495 584,515 L592,526 L601,505 C604,485 602,470 594,454Z", "M620,384 C617,345 630,325 648,325 C664,325 671,342 669,364 L672,392 H636Z")
BK_OVER = "M400,150 H652 L641,340 V395 L656,430 V620 H400Z"      # what hangs over the helmet; the curl on the right stays behind it


def _sharp(d, st, sw): return f'<path d="{d}" fill="none" stroke="{st}" stroke-width="{sw:.1f}" stroke-linejoin="miter" stroke-miterlimit="5"/>'
def plume(col, st, li=None, sw=7.4, back=False):
    """li: the light tone. sw: width of the outline in units. back: two pictures, under and over the helmet"""
    li = li or mix(dark(col, 1.1, 0, .92), "#ffffff", .16); d1, d2 = dark(col, .84, -.004, 1.06), dark(col, .64, -.006, 1.1)
    if back:
        q = 1 / 3.6; a = clip(BK, F(BK, col) + "".join(F(c, d1) for c in BK_SHADE) + "".join(F(c, d2) for c in BK_DEEP) + F(BK_LIT, col) + F(BK_SHINE, li) + "".join(F(c, st) for c in BK_CUTS)) + L(BK, st, sw / q)
        at = lambda s: f'<g transform="scale({q:.5f}) translate(-577 -357)">{s}</g>'
        return at(a), at(clip("M400,398 H664 V620 H400Z", f'<g transform="translate(9 9)"><g opacity=".34">{F(BK, "#22305a")}{L(BK, "#22305a", sw / q)}</g></g>') + clip(BK_OVER, a))
    q = 1 / 10.5
    return f'<g transform="scale({q:.5f}) translate(-1204 -693)">' + clip(BODY, F(BODY, col) + F(TOP_SHADE, d1) + F(TOP_LIGHT, li) + F(LOW_SHADE, d1) + F(LOW_LIGHT, li) + F(LOW_DARK, d2) + "".join(F(c, st) for c in CUTS)) + _sharp(BODY, st, sw / q) + "</g>"
def holder(col, st, sw=6.6):
    """the flat ring the plume grows out of; the ridge of the helmet starts below it, so draw the ridge after it"""
    return S("M-19,0 C-19,-6 -14,-8 0,-8 C14,-8 19,-6 19,0 C19,5 17,8 12,8 H-12 C-17,8 -19,5 -19,0Z", col, st, sw, (-3, -4))
