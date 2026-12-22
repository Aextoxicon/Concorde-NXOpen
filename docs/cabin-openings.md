# Concorde doors and windows: what the sources actually specify

[中文](cabin-openings.zh-CN.md) · [Project](../README.md) · [Geometry checks](validation.md)

**Research note · 2026-12-22.** The default V4.3 exterior is unchanged. Dimensions below are in millimetres, width × height unless stated otherwise. L/R mean aircraft left/right facing forward; 1/2/3 denote forward, middle and aft here. These are working labels, not manufacturer station numbers.

## The most useful position measurement

[STBA / ICAA Région France, *Les passerelles*, December 1986, printed p. 119, PDF p. 120](https://www.stac.aviation-civile.gouv.fr/sites/default/files/passerelles.pdf#page=120), table **Famille F4**, row **CONCORDE**, lists **left door 1 only**. The table legend matters:

| Column | Value | Meaning |
|---|---:|---|
| Dimensions | 760 × 1,680 | Door dimensions for bridge planning |
| C | **12,650** | Aircraft nose to door centreline, not the hinge axis |
| E | 1,680 | Total width with the door open, not the door height |
| Sill, min–max | 4,470–4,970 | Height above ground, not above a fuselage datum |

The guide does not establish the probe convention or a transformation to model Z. A literal comparison to the trial Z of 14,900 gives a difference of 2,250 mm, **not** an instruction to move the door. Neither the ground sill nor the 140 mm difference between published forward and middle passenger sills defines a model Y offset.

## Which doors are on each side?

[Heritage Concorde, Fuselage Doors](https://www.heritageconcorde.com/concorde-fuselage-doors) describes two passenger doors on the left and four cabin service doors: two on the right opposite the passenger doors and one per side aft. All six can be used for evacuation. Both forward doors have an observation window. The aft service pair must not be confused with the separate [upper baggage door on the right](https://www.heritageconcorde.com/concorde-upper-baggage-compartment). Evacuation use alone does not prove a Type I rating.

| Position | Function | 1967 basic specification: clear opening | Production summary: nominal size | Production sill above ground |
|---|---|---:|---:|---:|
| L1 | Passenger | 762 × 1,676 | 760 × 1,670 | 4,880 |
| L2 | Passenger | 762 × 1,676 | 760 × 1,670 | 4,740 |
| R1 | Service | 610 × 1,219 | 610 × 1,220 | 4,880 |
| R2 | Service | **762** × 1,219 | **610** × 1,220 | 4,750 |
| L3 / R3 | Aft service | No individual mapping in the dimensions table | Generic service entry only | Not listed separately |

The [BAC / Sud-Aviation basic specification, 28 July 1967](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml) describes a 132-seat configuration. Its *Doors And Emergency Exits (Clear Opening)* table separately gives Type I 610 × 1,219, Type III 510 × 915, upper baggage 762 × 1,524 and lower baggage 838 × 990. The [Heritage Concorde production table](https://www.heritageconcorde.com/airframe-dimensions) groups service doors together. Keep the R2 width conflict open. The passenger height figures 1,670, 1,676 and 1,680 come from different tables; none specifies the developed length of the external skin.

## Comparing the drawing with the trial layout

The [BEA three-view drawing, Appendix 1](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf) has no station grid. On the 1,043 × 1,425 embedded bitmap, the 61.66 m dimension spans columns 65.5 to 1,018.5. Using `d = (u − 65.5) × 61660 / 953` on the **solid** outlines gives these estimates from the left dimension witness, not verified aircraft stations:

| Symbol | Column u | Approx. distance (m) | Trial Z (m) |
|---|---:|---:|---:|
| Forward | 254 | 12.2 | 14.9 |
| Middle | 470.5 | 26.2 | 28.1 |
| Aft | 751 | 44.4 | 47.1 |

Assuming ±1.5 px on the door centre and ±1 px on each witness changes a distance by about ±0.16 m. That excludes drawing and datum errors. Front-to-middle and middle-to-aft spacings are about 14.0 and 18.1 m versus 13.2 and 19.0 m in the trial. A uniform shift cannot reconcile both. Do not add the probe length to force agreement.

In the drawing, the window band lies roughly 71% and 58% of the way up the visible forward and middle door symbols. In the trial it is 41% at both; lowering both heads to a 1,490 mm side projection gives 46%. These are visual checks, not ground dimensions. The 1,490 mm variant, sill Y = −105, corner R112 and trial stations are **design choices**, not sourced measurements.

## Windows and missing evidence

The 1967 *Passenger Cabin Windows* section specifies structural apertures **122 wide × 180 high**, 53 left and 52 right, plus provision for one and two optional positions respectively. An [earlier bilingual description](https://www.cia.gov/readingroom/docs/CIA-RDP80-00247A004200400001-9.pdf#page=6) describes 45 per side, 55 cm in French versus 21.5 in (546.1 mm) in English. A visible pane is not a structural opening. [Toilet and galley blanks](https://www.heritageconcorde.com/concorde-fuselage-windows) and door observation windows require separate treatment. Neither the chosen 550 mm pitch nor the split into 21+32 and 21+31 is a verified production schedule.

Still missing: aircraft-specific stations and waterlines, floor-to-sill offsets, outer skin cutouts, hinge axes, radii, exit ratings and the installed glazing schedule. [Fuselage structure](https://www.heritageconcorde.com/airframe-structure) describes a region, not an exact door frame. [Science Museum Group CONC/A/02/072](https://collection.sciencemuseumgroup.org.uk/documents/aa110141291/drawing-entitled-installation-of-passenger-and-service-doors) is a Concorde 002 **catalogue lead**, not an inspected production drawing. The [maintenance archive](https://archive.org/details/mm_CHAP27) is a lead only; applicable ATA 06/52/53/56 pages have not been verified. No third-party scans are included.
