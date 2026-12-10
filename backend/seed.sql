-- Fjern tidligere, billedløse eksempelprojekter fra oversigten ved genkørsel.
UPDATE projekt
SET status = 'lukket'
WHERE (projekt_id, titel) IN (VALUES
    (1, 'Ejendomsprojekt i Hvidovre'),
    (2, 'Stationsboliger i Valby'),
    (3, 'Gårdhaveboliger i Roskilde'),
    (4, 'Rækkehuse i Køge')
)
AND NOT EXISTS (
    SELECT 1 FROM projektbillede WHERE projektbillede.projekt_id = projekt.projekt_id
);

INSERT INTO projekt (
    projekt_id,
    titel,
    beliggenhed,
    beskrivelse,
    minimum_ore,
    loebetid_maaneder,
    pladser_i_alt,
    optagede_pladser,
    afkastscenarie,
    risici,
    salgsvilkaar,
    status
) VALUES
(
    5,
    'Fra slidt murstensejendom til moderne byhus',
    'Esbjerg',
    'En klassisk murstensejendom på en hjørnegrund renoveres til seks ejerlejligheder med store vinduespartier og tagterrasse.',
    17500000,
    36,
    10,
    4,
    'Fiktivt regneeksempel: 4 % af 175.000 kr. svarer til 7.000 kr. før skat på ét år.',
    'Skjulte skader i bygningen kan gøre renoveringen dyrere. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
),
(
    6,
    'Byliv ved åen i hjertet af Aarhus',
    'Aarhus',
    'Ti ejerlejligheder fra ét til fire værelser på Åboulevarden, tæt på caféer, butikker og uddannelsessteder.',
    30000000,
    24,
    14,
    8,
    'Fiktivt regneeksempel: 4 % af 300.000 kr. svarer til 12.000 kr. før skat på ét år.',
    'Forsinkelser og lavere salgspriser end forventet kan påvirke afkastet. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
),
(
    7, 'Boliger ved Roskilde Fjord', 'Roskilde',
    'Ni rummelige ejerlejligheder med altan eller terrasse i en klassisk ejendom tæt på fjorden og havnen.',
    20000000, 30, 8, 3,
    'Fiktivt regneeksempel: 4 % af 200.000 kr. svarer til 8.000 kr. før skat på ét år.',
    'Skjulte skader kan gøre arbejdet dyrere. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.', 'aabent'
),
(
    8, 'Klassisk bygård i Odense centrum', 'Odense',
    'En bygård på Nørregade moderniseres til otte ejerlejligheder med nye køkkener, bad og energiforbedringer.',
    22500000, 30, 10, 4,
    'Fiktivt regneeksempel: 4 % af 225.000 kr. svarer til 9.000 kr. før skat på ét år.',
    'Materialepriser og forsinkelser kan øge omkostningerne. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.', 'aabent'
),
(
    9, 'Klassisk Amager-karré tæt på strand og metro', 'København',
    'Tolv ejerlejligheder i en rød murstensejendom i Sundbyøster, tæt på metroen og Amager Strand.',
    35000000, 42, 14, 8,
    'Fiktivt regneeksempel: 4 % af 350.000 kr. svarer til 14.000 kr. før skat på ét år.',
    'Lavere salgspriser eller forsinkelser kan påvirke afkastet. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.', 'aabent'
),
(
    10, 'Nybyggeri med gavlhuse i Silkeborg', 'Silkeborg',
    'Syv nye boliger i røde mursten med altaner eller terrasser og butikker i stueetagen.',
    27500000, 36, 12, 5,
    'Fiktivt regneeksempel: 4 % af 275.000 kr. svarer til 11.000 kr. før skat på ét år.',
    'Byggetilladelser og entreprenørarbejde kan forsinke projektet. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.', 'aabent'
)
ON CONFLICT(projekt_id) DO NOTHING;

INSERT INTO projektbillede (billede_id, projekt_id, filsti, billedtype, alt_tekst) VALUES
    (1, 5, 'projects/esbjerg/foer.webp', 'grund', 'Esbjerg: Ejendommen før renovering'),
    (2, 5, 'projects/esbjerg/efter.webp', 'planlagt_byggeri', 'Esbjerg: Visualisering af det renoverede byhus'),
    (3, 5, 'projects/esbjerg/plantegning-beskaaret.png', 'planlagt_byggeri', 'Esbjerg: Plantegning'),
    (4, 6, 'projects/aarhus/foer.jpg', 'grund', 'Aarhus: Ejendommen før projektet'),
    (5, 6, 'projects/aarhus/plantegning-1-2-vaer.png', 'planlagt_byggeri', 'Aarhus: Plantegning med 1–2 værelser'),
    (6, 6, 'projects/aarhus/plantegning-3-vaer-78.png', 'planlagt_byggeri', 'Aarhus: Plantegning med 3 værelser, 78 m²'),
    (7, 6, 'projects/aarhus/plantegning-3-vaer-86.png', 'planlagt_byggeri', 'Aarhus: Plantegning med 3 værelser, 86 m²'),
    (8, 6, 'projects/aarhus/plantegning-4-vaer.png', 'planlagt_byggeri', 'Aarhus: Plantegning med 4 værelser'),
    (9, 7, 'projects/roskilde/foer.jpg', 'grund', 'Roskilde: Ejendommen ved fjorden'),
    (10, 7, 'projects/roskilde/plantegning.png', 'planlagt_byggeri', 'Roskilde: Plantegning'),
    (11, 8, 'projects/odense/foer.jpg', 'grund', 'Odense: Bygården før modernisering'),
    (12, 8, 'projects/odense/plantegning-oversigt.png', 'planlagt_byggeri', 'Odense: Oversigt over plantegninger'),
    (13, 9, 'projects/koebenhavn/foer.jpg', 'grund', 'København: Ejendommen på Amager'),
    (14, 9, 'projects/koebenhavn/plantegning.png', 'planlagt_byggeri', 'København: Plantegning'),
    (15, 10, 'projects/silkeborg/foer.jpg', 'grund', 'Silkeborg: Ejendommen før projektet'),
    (16, 10, 'projects/silkeborg/efter.jpg', 'planlagt_byggeri', 'Silkeborg: Visualisering af projektet'),
    (17, 10, 'projects/silkeborg/plantegning-mejerigaarden.png', 'planlagt_byggeri', 'Silkeborg: Plantegning for Mejerigården'),
    (18, 6, 'projects/aarhus/efter.jpg', 'planlagt_byggeri', 'Aarhus: Visualisering af planlagt projekt'),
    (19, 7, 'projects/roskilde/efter.jpg', 'planlagt_byggeri', 'Roskilde: Visualisering af planlagt projekt'),
    (20, 8, 'projects/odense/efter.jpg', 'planlagt_byggeri', 'Odense: Visualisering af planlagt projekt'),
    (21, 9, 'projects/koebenhavn/efter.jpg', 'planlagt_byggeri', 'København: Visualisering af planlagt projekt')
ON CONFLICT(billede_id) DO NOTHING;
