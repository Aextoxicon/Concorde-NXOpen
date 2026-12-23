# Concorde doors and windows: what the sources actually specify

[中文](cabin-openings.zh-CN.md) · [Project](../README.md) · [Geometry checks](validation.md)

**Research note · 2026-12-22.** The default V4.3 exterior is unchanged. Dimensions below are in millimetres, width × height unless stated otherwise. L/R mean aircraft left/right facing forward; 1/2/3 denote forward, middle and aft here. These are working labels, not manufacturer station numbers.

## The most useful position measurement

[STBA / ICAA Région France, *Les passerelles*, December 1986, printed p. 119, PDF p. 120](https://www.stac.aviation-civile.gouv.fr/sites/default/files/passerelles.pdf#page=120), table **Famille F4**, row **CONCORDE**, lists **left door 1 only**. A page-level image re-read on 2026-12-22 confirmed there is no mid- or rear-door axis row in this table; the row shows only door N°1 (0.76 × 1.68 m), C = 12,650, E = 1,680, sill 4,470–4,970, O = NC. The table legend matters:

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

The [BAC / Sud-Aviation basic specification, 28 July 1967](https://www.jellybooks.com/cloud_reader/excerpts/cUj2tDXjFNaa3oi2uL7S2PpL/bwells/streamer/xhtml/part1.xhtml) describes a 132-seat configuration. Its cabin-access text specifies the port passenger-door bays at FR13–15 and FR38–40; an upper starboard freight door at FR79–81; one Type III exit per side at FR49–50; and one outward-opening Type I exit per side at FR70–72. Its *Doors And Emergency Exits (Clear Opening)* table separately gives Type I 610 × 1,219, Type III 510 × 915, upper baggage 762 × 1,524 and lower baggage 838 × 990. These frame bands are a new FACT, but do not identify an individual door-centre axis or provide millimetre stations. They apply to the 1967 basic specification and must not be silently mapped to production. The [Heritage Concorde production table](https://www.heritageconcorde.com/airframe-dimensions) groups service doors together. Keep the R2 width conflict open. The passenger height figures 1,670, 1,676 and 1,680 come from different tables; none specifies the developed length of the external skin.

## Comparing the drawing with the trial layout

The [BEA three-view drawing, Appendix 1](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf) has no station grid. On the 1,043 × 1,425 embedded bitmap, the 61.66 m dimension spans columns 65.5 to 1,018.5. Using `d = (u − 65.5) × 61660 / 953` on the **solid** outlines gives these estimates from the left dimension witness, not verified aircraft stations:

| Symbol | Column u | Approx. distance (m) | Trial Z (m) |
|---|---:|---:|---:|
| Forward | 254 | 12.2 | 14.9 |
| Middle | 470.5 | 26.2 | 28.1 |
| Aft | 751 | 44.4 | 47.1 |

Assuming ±1.5 px on the door centre and ±1 px on each witness changes a distance by about ±0.16 m. That excludes drawing and datum errors. Front-to-middle and middle-to-aft spacings are about 14.0 and 18.1 m versus 13.2 and 19.0 m in the trial. A uniform shift cannot reconcile both. Do not add the probe length to force agreement.

In the drawing, the window band lies roughly 71% and 58% of the way up the visible forward and middle door symbols. In the trial it is 41% at both; lowering both heads to a 1,490 mm side projection gives 46%. These are visual checks, not ground dimensions. The mirrored doors and trial dimensions are design choices, not factory measurements.

### Optional cockpit glazing

The [nose-up G-BOAE photo](https://www.heritageconcorde.com/g-boae-212) shows the outer visor ahead of two short side windows. The [BEA three-view](https://bea.aero/fileadmin/documents/docspa/2000/f-sc000725a/pdf/appendix1p.pdf) informed the panel divisions. The model scales the side view against the nose and first door, not certified stations. The six outer visor panes are distinct from the [two underlying windscreens](https://www.heritageconcorde.com/concorde-fuselage-windows), which are not modelled. The old roof sheets have been removed from the generator.

## Windows and missing evidence

The 1967 *Passenger Cabin Windows* section specifies structural apertures **122 wide × 180 high**, 53 left and 52 right, plus provision for one and two optional positions respectively. An [earlier bilingual description](https://www.cia.gov/readingroom/docs/CIA-RDP80-00247A004200400001-9.pdf#page=6) describes 45 per side, 55 cm in French versus 21.5 in (546.1 mm) in English. A visible pane is not a structural opening. [Toilet and galley blanks](https://www.heritageconcorde.com/concorde-fuselage-windows) and door observation windows require separate treatment. Neither the chosen 550 mm pitch nor the split into 21+32 and 21+31 is a verified production schedule.

Still missing: aircraft-specific stations and waterlines, floor-to-sill offsets, outer skin cutouts, hinge axes, radii, exit ratings and the installed glazing schedule. [Fuselage structure](https://www.heritageconcorde.com/airframe-structure) describes a region, not an exact door frame. [Science Museum Group CONC/A/02/072](https://collection.sciencemuseumgroup.org.uk/documents/aa110141291/drawing-entitled-installation-of-passenger-and-service-doors) is a Concorde 002 **catalogue lead**, not an inspected production drawing. The [Internet Archive maintenance collection](https://archive.org/details/mm_CHAP27) contains a third-party scan of Concorde ATA 06, *Dimensions and Areas*, labeled EFFECTIVITY: ALL. It provides zone references but no formal frame-to-datum schedule; the collection has no ATA 52 or ATA 53 chapter. Provenance and reuse rights are unclear, so this is a lead only, not an authorized engineering input. No manual values or third-party scans are included here.

## What to search next

Search the following in order; each step requires an original or explicitly applicable production source, not a geometry guess:

1. **Production frame-to-datum conversion.** Request the station/datum plan and check the meaning of frame numbers, aircraft nose/probe convention and X-axis. The museum records [CONC/B/03/018 reference planes](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142705) and [CONC/B/03/081 frame location](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142768) belong to the 002 prototype archive, so confirm applicability before use. Seek an authorized ATA 06/general-dimensions source for a named production airframe; the third-party scan linked above does not define the required conversion. Never multiply frame number by average pitch.
2. **Door surround and installed panel geometry.** Seek the actual drawing images and revision/effectivity for **CONC/A/02/071–072, /076–077** and catalogued related surround/assembly drawings. Those leads are prototype-002 records; they can clarify opening versus skin cutout, panel outline, hinges and motion, but do not prove production conformity. Search for authorized ATA 52 pages and a production effectivity list.
3. **Floor/waterline and sill.** Follow **CONC/B/03/029** for floor/seat-rail geometry only as a prototype lead, then seek an authorized production floor/waterline section (ATA 53 or approved reference-plane sheet). Record landing-gear/load condition for any ground sill. An airport sill range cannot become a fuselage Y value on its own.
4. **As-fitted glazing and exit schedule.** Seek a serial-specific cabin/window/blanking schedule and applicable ATA 56/52 or airline configuration pages. Separate optional structural provisions, installed blanks, ordinary passenger windows, the two forward door observation windows and the rear service doors. Confirm exit type from the approved exit plan rather than evacuation use alone.

**Potential 1972 specification lead:** the [University of Miami Special Collections catalogue](https://atom.library.miami.edu/asm0341-id330961-id332162-id332251-id332610-id332612) lists a file titled *Technical Specification: Concorde*, dated 1972, under Pan Am's Supersonic Transport records. The item record gives no content, edition, variant or digital object, so it is not yet identified as the standard-version specification or as production-applicable. The [parent Pan Am collection](https://atom.library.miami.edu/asm0341) is open for research but held off campus; ask the archive whether this item matches TRAC 27132 and what access/reproduction terms apply. This is a catalogue lead, not engineering evidence.

**Already screened:** the 1967 basic specification, STBA/ICAA bridge-planning table, BEA Appendix 1 and Heritage public airframe/door/window pages. SMG records provide drawing leads but not the drawing contents. The Internet Archive collection contains an ATA 06 chapter, but the chapter has no frame-to-datum table and the collection has no ATA 52/53 chapter. Its provenance and reuse rights are unclear; do not treat it as an authorized production geometry source.

**Excluded:** an RAeS-hosted scan search surfaced the 1970 RAE TR 70173, whose reproduced report body is marked **“RESTRICTED - COMMERCIAL - IN - CONFIDENCE.”** It is not a permissible public geometric input in this project without a rights-holder clarification. No table values from it are adopted or reproduced here.

## This search round · 2026-12-22

The [official MSL/0245/09 catalogue record](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110136075) describes a 1967 CX/65 **pre-production** fuselage-stations drawing and explicitly says it illustrates fuselage shapes at different stations. This is stronger identification than the older collection-page summary; it still supplies no station ordinates in the record. The record's download-details link returned the Science Museum error page, so the drawing image was not obtained.

Two more frame/floor leads were resolved to item-level catalogue pages:

- [CONC/B/03/081, Fig. 9-3](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142768), dated by the archive 1964–1969. It sits under the Concorde 002 prototype archive; the content field is blank. Its title matches the separate [CONC/A/05/F2/39 record](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110141684), 1961–1974 series range, also with a blank content field. Treat these as two catalogue records for a drawing title, not two independent dimensions.
- [CONC/B/03/088, Fig. 9-13](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142775) is an item-level *Cabin floor geometry, seat rail diagram*. It is dated within the 1964–1968 CONC/B/03 series and sits in the 002 archive. The scope field is blank. It is distinct from [CONC/B/03/029, prototype Fig. 2-3](https://archives.sciencemuseumgroup.ac.uk/Details/archive/110142716); neither catalogue description gives a floor height or geometry.

The FAA [TCDS A45EU Rev. 3 PDF](https://openairdocs.org/files/sha256/17/79/177963dee43f80c66871a17db65bb548ab0b3fadce18d695651c2c4eecbf600f) was fetched and its page 4 re-read. It defines the CG datum as a vertical plane **8.333 ft forward of Fuselage Station XA.0**, and gives the C0/leading-edge and rigging-point offsets from that datum. It does not tie XA.0 to the nose/probe, nor convert Concorde basic-spec frame bands to production longitudinal positions. No door coordinate follows from these datum facts alone.

A separate search hit names `ATA 06.pdf` under an Internet Archive directory called `ata-27`; that file's aircraft identity/effectivity remains unverified. Separately, the [mm_CHAP27 collection](https://archive.org/details/mm_CHAP27) contains that Concorde ATA 06 chapter; see the earlier caveat here. It still lacks ATA 52/53. An engineering.com CH06 candidate returned HTTP 403 and has no verified Concorde title/effectivity; it remains an unverified search hit, not source evidence.

The [Archives nationales' reproduction guidance](https://www.archives-nationales.culture.gouv.fr/quelles-sont-les-modalites-de-reproduction-et-de-reutilisation) says most freely communicable records can be reproduced on site or remotely, except fragile material; restricted records require a separate reproduction authorization. The [virtual reading-room guide](https://www.archives-nationales.culture.gouv.fr/methodologie-de-recherche-en-salle-de-lecture-virtuelle) says the archival *cote* is required to request items. This establishes a lawful request route, not the individual communicability, fees or delivery format for TRAC 27128/27132.

A directly inspected third-party image index for [Air International, February 1976, “Concorde … Cleared for Service”](https://aviadejavu.ru/Site/Arts/Art65455.htm) labels G-BOAC as a production-standard aircraft and says the side/top/front drawing is a standard-production form. The viewed image has no station grid, scale, or numeric dimensions. It is a qualitative view source only; the magazine-image rights are unclear and the page image is not retained here. The host blog's advertised full magazine scan was not downloaded.

A search for Concorde door and frame-pitch language produced a tempting but false match: Cranfield's 1967 *Aeroplane design studies* describes the hypothetical general-purpose GP63/GP65 transport, not Concorde. Its repository record identifies those study aircraft and explicitly requires permission before downloading or redistribution. Snippets from that study are not used as Concorde dimensions, and the full text was not downloaded.

The RAeS record for its 147-page 2009 additional-conference-material PDF confirms that it contains several papers. A search-index snippet shows a forward-frame/station table, but the same PDF also reproduces RAE TR 70173, visibly marked “RESTRICTED - COMMERCIAL - IN - CONFIDENCE”. The page-level context, rights and configuration of that table could not be established. It is treated as part of the restricted lead (PS-44), with no values transcribed or used; direct PDF retrieval stalled.

The next useful action is now a specific archive request: ask SMG for copies of MSL/0245/09, CONC/B/03/018, CONC/B/03/081, CONC/A/05/F2/39, and CONC/B/03/088; ask for revision/effectivity and whether geometry is supplied as raster, scan or ordinates. State the target as a named **production** airframe and request any matching production frame-to-X datum schedule. Until supplied, all millimetre station, sill-to-waterline and skin-opening dimensions remain unknown.

Two wider archive searches add better production-era request targets, still only at the catalogue level:

- The [French National Archives inventory 19810617/36–37](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfIR.action?irId=FRAN_IR_006463#2) lists **TRAC 27128**: the joint Aérospatiale/BAC Air France technical specification (414 pages, English, March 1977), plus a standard-version specification (303 pages, English, July 1973). **TRAC 27129** includes a bilingual 18-chapter technical notice and TSF270 entry-into-service performance data; **TRAC 27130** is the 1970 TSS standards set. A separate [19810617/40 item](https://www.siv.archives-nationales.culture.gouv.fr/siv/rechercheconsultation/consultation/ir/pdfUD.action?irId=FRAN_IR_006463&udId=d_40) lists **TRAC 27132**, second edition of the standard-version specification (293 pages, November 1972), and weight-estimate/update annexes. **TRAC 27131** is the [1962 two-configuration proposal](https://francearchives.gouv.fr/en/facomponent/4cd553d88a5bf0645bdfc37a62ddb3eef0a83440), with later updates in 1976/78. The French archival SIV host was not reachable this round, so none of these texts has been obtained or read.
- The same inventory lists **TRAC 28103**, a 3-page Air France *Technical data and general description of Concorde* leaflet dated January 1976. No digital copy or stated contents were located; this remains a record to request, not a dimensional source.
- The [Aerospace Bristol BAC archive](https://aerospacebristol.org/archives) is a named custodian with a staffed, appointment-only reading room (the archive page gives a two-hour visit limit). National Archives Discovery points to [ET3/3/78](https://discovery.nationalarchives.gov.uk/details/r/fc680554-2986-4c54-ac48-9cecc7f28168) (1963–72 systems/structures including window/rubber seals; some material may be confidential), [ET3/3/81](https://discovery.nationalarchives.gov.uk/details/r/6d2823b6-88c2-44bc-bcd6-ed31e1a24070) (1964–76 structures, visors and windows), and [ET3/3/52](https://discovery.nationalarchives.gov.uk/details/r/b02f522a-72fc-4ff9-b08f-d58d592026bd) (1967–78 passenger-cabin specifications and designs). The [PH1/C519C](https://discovery.nationalarchives.gov.uk/details/r/fc00de9a-6315-4d30-bb14-72a0ceb9be67) and C519F records are photographs/negatives of a *Concorde 01* door structure, a pre-production visual lead rather than a production dimension drawing. Contact details and copy permissions should be established with the holder before arranging access.
- **ET2/CONC/3, “Concorde Engineering Notes”** is described by [Discovery](https://discovery.nationalarchives.gov.uk/details/r/efded9c4-085e-446c-a177-9f09674e5693) as also having a digital scan, but the TNA record page returned “Restricted” and does not establish public download rights. It remains an enquiry lead only.

The next request should ask the Archives nationales for TRAC 27128, TRAC 27132, TRAC 27129, TRAC 27135, TRAC 27136 and TRAC 28103 contents, including any Chapter 06 station/coordinate-system, door pages and revision/effectivity tables; then ask Aerospace Bristol for item-level access conditions and production effectivity for ET3/3/78, /81, /52 and PH1/C519C/F.
