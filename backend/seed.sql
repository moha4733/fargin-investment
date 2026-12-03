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
) VALUES (
    1,
    'Ejendomsprojekt i Hvidovre',
    'Hvidovre',
    'Fiktivt projekt med planlagt byggeri af nye boliger.',
    25000000,
    36,
    8,
    5,
    'Fiktivt regneeksempel: 4 % af 250.000 kr. svarer til 10.000 kr. før skat på ét år.',
    'Byggeriet kan blive forsinket eller dyrere end planlagt. Investoren kan tabe penge.',
    'Salg af andelen følger projektets aftalevilkår og kan kræve en køber.',
    'aabent'
)
ON CONFLICT(projekt_id) DO NOTHING;