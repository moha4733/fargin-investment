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
    2,
    'Stationsboliger i Valby',
    'Valby',
    'Fiktivt projekt med nye lejeboliger nær Valby Station.',
    30000000,
    48,
    12,
    5,
    'Fiktivt regneeksempel: 5 % af 300.000 kr. svarer til 15.000 kr. før skat på ét år.',
    'Byggeriet kan blive forsinket, og lejeindtægterne kan blive lavere end forventet. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
),
(
    3,
    'Gårdhaveboliger i Roskilde',
    'Roskilde',
    'Fiktivt projekt med renovering af en eksisterende ejendom og etablering af en fælles gårdhave.',
    20000000,
    30,
    6,
    4,
    'Fiktivt regneeksempel: 4 % af 200.000 kr. svarer til 8.000 kr. før skat på ét år.',
    'Skjulte skader kan gøre renoveringen dyrere end planlagt. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
),
(
    4,
    'Rækkehuse i Køge',
    'Køge',
    'Fiktivt projekt med opførelse af rækkehuse med små private haver.',
    35000000,
    42,
    10,
    9,
    'Fiktivt regneeksempel: 4 % af 350.000 kr. svarer til 14.000 kr. før skat på ét år.',
    'Materialepriser og forsinkelser kan øge byggeomkostningerne. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
)
ON CONFLICT(projekt_id) DO NOTHING;